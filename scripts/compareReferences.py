#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Copyright (c) 2026, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#

"""
Compare the results of a non regression test with its references.

Exit code: 0 if there is no difference, 1 if there are differences, 2 if the comparison could not be done.
"""

import argparse
import os
import sys
import zipfile

from nrtReferences import NrtError, NrtTest, get_build_type


def get_argparser():
    parser = argparse.ArgumentParser(description="Compare the results of a non regression test with its references")
    parser.add_argument("root", help="directory of the kind of test, for example tests/main_sa")
    parser.add_argument("testdir", help="name of the test")
    parser.add_argument("config", help="simulation configuration file, relative to root")
    parser.add_argument("--verbose", "-v", action="store_true", help="also print the files without difference or not checked")
    parser.add_argument("--output-zip", help="name of the archive, in the results of the test, to extract before the comparison")
    return parser


def extract_results(test, archive_name):
    archive_path = os.path.join(test.results, archive_name)
    try:
        with zipfile.ZipFile(archive_path) as archive:
            archive.extractall(test.results)
    except (OSError, zipfile.BadZipFile) as e:
        raise NrtError("cannot extract {}: {}".format(archive_path, e))


def compare(test, verbose):
    """Compare all the files of a test, print the differences and return their number"""
    pairs = test.get_pairs()
    if not any(pair.has_reference() for pair in pairs):
        print("[ERROR] {}: no reference in {}".format(test, test.references))
        return 1

    nb_differences = 0
    for pair in pairs:
        if not pair.has_reference():
            if verbose:
                print("{}: no reference, not checked".format(pair.result))
        elif not pair.has_result():
            if pair.is_produced:
                print("[ERROR] {}: result not found, although there is a reference {}".format(pair.result, pair.reference))
                nb_differences += 1
            elif verbose:
                print("{}: not produced by a {} build, not checked".format(pair.result, test.build_type))
        else:
            message = pair.compare()
            if message is not None:
                print("[ERROR] {} is different from reference {}\n{}".format(pair.result, pair.reference, message))
                nb_differences += 1
            elif verbose:
                print("{}: no difference".format(pair.result))
    return nb_differences


def main():
    options = get_argparser().parse_args()
    try:
        test = NrtTest(options.root, options.testdir, get_build_type(), os.path.join(options.root, options.config))
        if options.output_zip:
            extract_results(test, options.output_zip)
        nb_differences = compare(test, options.verbose)
    except (NrtError, ImportError) as e:
        print("[ERROR] {}".format(e))
        return 2
    if nb_differences > 0:
        print("{}: {} file(s) with differences".format(test, nb_differences))
        return 1  # not the number of differences, as an exit code is modulo 256
    return 0


if __name__ == "__main__":
    sys.exit(main())
