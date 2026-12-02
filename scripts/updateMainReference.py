#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Copyright (c) 2021, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#

"""
Update the references of the non regression tests with the results of their last execution.

Only the references that are different from the results are updated, and no reference is ever removed.

Execution requires to have the modules iidmDiff and constraintsDiff from dynawo library scripts (nrt_diff) in the
python path. To add them: `export PYTHONPATH=$PYTHONPATH:<DYNAWO_DEPLOY>/sbin/nrt/nrt_diff` before calling this
script, where DYNAWO_DEPLOY is the path to the dynawo deploy installation used by DFL.

Exit code: 0 if everything is up to date or updated, 1 if some references could not be checked although they should
have been, 2 if the update could not be done.
"""

import argparse
import fnmatch
import os
import sys
import xml.etree.ElementTree as ET

from nrtReferences import FULL_OUTPUTS_BUILD_TYPES, NrtError, find_tests, get_build_type

TESTS_ROOT = os.path.realpath(os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "tests"))


def get_argparser():
    parser = argparse.ArgumentParser(description="Update the references of the non regression tests with the results of their last execution")
    parser.add_argument("filters", nargs="*", metavar="filter",
                        help="tests to update, for example main_sa/launch or 'main*/launch_*' (default: all)")
    parser.add_argument("--dry-run", action="store_true", help="print what would be done, without writing anything")
    parser.add_argument("--create", action="store_true", help="create the missing references (requires a filter)")
    parser.add_argument("--partial", action="store_true", help="allow a build that does not produce all the outputs (Release)")
    return parser


def select_tests(tests, filters):
    if not filters:
        return tests
    selected = set()
    for pattern in filters:
        matching = [test for test in tests if fnmatch.fnmatchcase(str(test), pattern)]
        if not matching:
            raise NrtError("no test matches {}".format(pattern))
        selected.update(matching)
    return [test for test in tests if test in selected]


def is_well_formed(path):
    """All the files with a reference are XML files: check that the result was not truncated, by a crash for example"""
    try:
        ET.parse(path)
        return True
    except ET.ParseError:
        return False


class Updater:
    def __init__(self, options):
        self.create = options.create
        self.dry_run = options.dry_run
        self.written = []       # references updated or created
        self.missing = []       # results that should have been produced, or that cannot be used
        self.unchecked = []     # references that the current build cannot check
        self.no_reference = []  # results without reference, in a test that has other references
        self.tests_without_reference = []  # tests without any reference

    def update(self, test):
        if test.has_shared_references():
            # a difference must not be hidden by an update: it has to be updated by, or fixed in, the test that owns the references
            print("{}: ignored, uses the references of {}/{}".format(test, test.kind, test.reference_name))
            return
        pairs = test.get_pairs()
        if not test.has_results():
            self.missing.append("{}: no result, was the test run?".format(test))
            return
        if not self.create and not any(pair.has_reference() for pair in pairs):
            # probably on purpose (for example a test that must fail): do not list all its files
            if pairs:
                self.tests_without_reference.append(str(test))
            return
        for pair in pairs:
            if not pair.has_result():
                if pair.is_produced:
                    self.missing.append("{}: result not found".format(pair.result))
                else:
                    self.unchecked.append(pair.reference)
            elif not pair.has_reference():
                if self.create:
                    self._write(pair, "create")
                else:
                    self.no_reference.append(pair.result)
            elif pair.compare() is not None:
                self._write(pair, "update")

    def _write(self, pair, action):
        if not is_well_formed(pair.result):
            self.missing.append("{}: invalid XML file".format(pair.result))
            return
        if not self.dry_run:
            pair.update_reference()
        print("{}{} {}".format("[dry run] " if self.dry_run else "", action, pair.reference))
        self.written.append(pair.reference)

    def print_summary(self):
        print_list("reference(s) that the current build does not check", self.unchecked)
        print_list("result(s) without reference, use --create to create them", self.no_reference)
        if self.tests_without_reference:
            print("\n{} test(s) without any reference, ignored: {}".format(len(self.tests_without_reference), ", ".join(self.tests_without_reference)))
        print_list("[ERROR] missing or invalid result(s), the references are left unchanged", self.missing)
        print("\n{} reference(s) {}".format(len(self.written), "to write" if self.dry_run else "written"))


def print_list(title, elements):
    if elements:
        print("\n{} {}:".format(len(elements), title))
        for element in elements:
            print("  " + element)


def main():
    parser = get_argparser()
    options = parser.parse_args()
    if options.create and not options.filters:
        # without filter it would also create references for the tests that are not supposed to have some
        parser.error("--create requires a filter")
    try:
        build_type = get_build_type()
        if build_type not in FULL_OUTPUTS_BUILD_TYPES and not options.partial:
            raise NrtError("a {} build does not produce all the outputs: use a {} build, or --partial to update only what is produced".format(
                build_type, " or ".join(FULL_OUTPUTS_BUILD_TYPES)))
        updater = Updater(options)
        for test in select_tests(find_tests(TESTS_ROOT, build_type), options.filters):
            updater.update(test)
    except (NrtError, ImportError, OSError) as e:
        print("[ERROR] {}".format(e))
        return 2
    updater.print_summary()
    return 1 if updater.missing else 0


if __name__ == "__main__":
    sys.exit(main())
