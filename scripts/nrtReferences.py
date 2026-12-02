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
Description of the files of the non regression tests that have a reference.

This is the only place that associates a result file with its reference file and the way to compare them.
It is used both to compare the results and to update the references, so that what is compared is what is updated.
"""

import json
import os
import shutil
from itertools import zip_longest

RESULTS_DIR = "resultsTestsTmp"
REFERENCE_DIR = "reference"

# Build types in which DynaFlow Launcher produces all the outputs, whatever the configuration
FULL_OUTPUTS_BUILD_TYPES = ("Debug", "Coverage")
BUILD_TYPES = FULL_OUTPUTS_BUILD_TYPES + ("Release",)

# Kinds of tests, by test directory
STEADY_STATE = "main"
SECURITY_ANALYSIS = "main_sa"
STEADY_STATE_AND_SECURITY_ANALYSIS = "main_n_sa"
UNIT_TESTS = "outputs"
KINDS = (STEADY_STATE, SECURITY_ANALYSIS, STEADY_STATE_AND_SECURITY_ANALYSIS, UNIT_TESTS)

# Outputs produced by default by a Release build (see Configuration::updateChosenOutput)
RELEASE_STEADY_STATE_OUTPUTS = frozenset(["STEADYSTATE"])
RELEASE_SECURITY_ANALYSIS_OUTPUTS = frozenset(["CONSTRAINTS", "LOSTEQ"])


# Tests that have no reference of their own, but are compared with the references of another test of the same kind.
# The results must be identical, except the name of the test in the names and in the content of the .par and .dyd files.
SHARED_REFERENCES = {}
for _kind in (STEADY_STATE, SECURITY_ANALYSIS, STEADY_STATE_AND_SECURITY_ANALYSIS):
    SHARED_REFERENCES[(_kind, "launch_archive")] = "launch"
    SHARED_REFERENCES[(_kind, "launch_archive_named")] = "launch"


class NrtError(Exception):
    """Error in the environment or in the arguments, as opposed to a difference with a reference"""


def get_build_type():
    build_type = os.getenv("DYNAFLOW_LAUNCHER_BUILD_TYPE")
    if build_type not in BUILD_TYPES:
        raise NrtError("environment variable DYNAFLOW_LAUNCHER_BUILD_TYPE must be one of {} (current value: {})".format(
            ", ".join(BUILD_TYPES), build_type))
    return build_type


def read_lines(path):
    """Read the lines of a text file, with universal newlines"""
    with open(path, encoding="utf-8") as text_file:
        return text_file.readlines()


def read_result_lines(path):
    """
    Read the lines of a text result, as they must be in the reference

    DynaFlow Launcher generates absolute paths: they are made relative to its home directory, as the references
    must not depend on the machine.
    """
    dfl_home = os.getenv("DYNAFLOW_LAUNCHER_HOME")
    if not dfl_home:
        raise NrtError("environment variable DYNAFLOW_LAUNCHER_HOME needs to be defined")
    dfl_home = dfl_home.replace("\\", "/").rstrip("/") + "/"  # replace backslashes by slashes (for Windows compatibility)
    return [line.replace(dfl_home, "") for line in read_lines(path)]


def compare_text(result, reference, name_replacement=None):
    """
    Compare two text files line by line

    name_replacement: pair (text, replacement) to apply to the reference when it is the one of another test. It is not
    applied to the result, otherwise a result containing by mistake the name of the other test would not be detected.
    """
    # the absolute paths are not filtered in the reference: there must be none, so they must be detected as a difference
    reference_lines = read_lines(reference)
    if name_replacement:
        reference_lines = [line.replace(*name_replacement) for line in reference_lines]
    lines = zip_longest(read_result_lines(result), reference_lines)
    for number, (result_line, reference_line) in enumerate(lines, start=1):
        if result_line != reference_line:
            return "first difference at line {}".format(number)
    return None


# The modules of dynawo are imported only when needed: they require dynawo nrt_diff directory to be in the python path

def compare_iidm(result, reference):
    import iidmDiff
    (nb_differences, message) = iidmDiff.OutputIIDMCloseEnough(result, reference)
    return message if nb_differences > 0 else None


def compare_constraints(result, reference):
    import constraintsDiff
    (nb_differences, message) = constraintsDiff.output_constraints_close_enough(result, reference)
    return message if nb_differences > 0 else None


class FilePair:
    """A result file, the associated reference file, and the way to compare them"""

    def __init__(self, result, reference, comparator, is_produced, name_replacement=None):
        self.result = result
        self.reference = reference
        self.comparator = comparator
        self.is_produced = is_produced  # False if the current build is not supposed to produce the result
        self.name_replacement = name_replacement  # only when the reference is the one of another test

    def has_result(self):
        return os.path.isfile(self.result)

    def has_reference(self):
        return os.path.isfile(self.reference)

    def compare(self):
        """Return a description of the differences, None if there is no difference"""
        try:
            if self.comparator is compare_text:
                return compare_text(self.result, self.reference, self.name_replacement)
            return self.comparator(self.result, self.reference)
        except (NrtError, ImportError):
            raise
        except (Exception, SystemExit) as e:  # dynawo scripts may call exit()
            return "comparison failed: {}".format(e)

    def update_reference(self):
        """Write the reference from the result, with the same filtering of the absolute paths as in the comparison"""
        if self.name_replacement:
            raise NrtError("{} is shared: it can be updated only by the test it belongs to".format(self.reference))
        directory = os.path.dirname(self.reference)
        if not os.path.isdir(directory):
            os.makedirs(directory)
        if self.comparator is compare_text:
            lines = read_result_lines(self.result)
            with open(self.reference, "w", encoding="utf-8", newline="\n") as reference_file:
                reference_file.writelines(lines)
        else:
            shutil.copyfile(self.result, self.reference)


class NrtTest:
    """A non regression test"""

    def __init__(self, root, name, build_type, config_path=None):
        """
        root: directory of the kind of test, for example tests/main_sa
        name: name of the test
        config_path: configuration of the simulation, by default the one found from the name of the test
        """
        self.root = os.path.realpath(root)
        self.kind = os.path.basename(self.root)
        if self.kind not in KINDS:
            raise NrtError("unknown kind of test {}: must be one of {}".format(self.kind, ", ".join(KINDS)))
        self.name = name
        self.build_type = build_type
        self.results = os.path.join(self.root, RESULTS_DIR, name)
        self.reference_name = SHARED_REFERENCES.get((self.kind, name), name)
        self.references = os.path.join(self.root, REFERENCE_DIR, self.reference_name)
        self.config_path = config_path or os.path.join(self.root, "res", "config_" + name + ".json")

    def __str__(self):
        return self.kind + "/" + self.name

    def has_results(self):
        return os.path.isdir(self.results)

    def has_shared_references(self):
        """True if the references are those of another test"""
        return self.reference_name != self.name

    def get_pairs(self):
        """All the pairs for which at least one of the result and the reference exists, sorted by reference"""
        pairs = self._top_level_pairs()
        if self.kind in (STEADY_STATE, STEADY_STATE_AND_SECURITY_ANALYSIS):
            outputs = self._produced_outputs(RELEASE_STEADY_STATE_OUTPUTS, False)
            pairs += self._output_pairs(outputs, "", "outputs/finalState/outputIIDM.xml", "outputs/constraints/constraints.xml",
                                        "outputs/lostEquipments/lostEquipments.xml")
        if self.kind in (SECURITY_ANALYSIS, STEADY_STATE_AND_SECURITY_ANALYSIS):
            outputs = self._produced_outputs(RELEASE_SECURITY_ANALYSIS_OUTPUTS, True)
            for contingency in self._contingencies():
                pairs += self._output_pairs(outputs, contingency, contingency + "/outputs/finalState/outputIIDM.xml",
                                            "constraints/constraints_" + contingency + ".xml",
                                            "lostEquipments/lostEquipments_" + contingency + ".xml")
        return sorted((pair for pair in pairs if pair.has_result() or pair.has_reference()), key=lambda pair: pair.reference)

    def _pair(self, result, reference, comparator, is_produced=True):
        name_replacement = (self._file_prefix(self.reference_name), self._file_prefix(self.name)) if self.has_shared_references() else None
        return FilePair(os.path.join(self.results, *result.split("/")), os.path.join(self.references, *reference.split("/")), comparator,
                        is_produced, name_replacement)

    @staticmethod
    def _file_prefix(test_name):
        """Beginning of the name of the files that contain the name of the test"""
        return "TestIIDM_" + test_name

    def _top_level_pairs(self):
        result_prefix = self._file_prefix(self.name)
        reference_prefix = self._file_prefix(self.reference_name)
        pairs = {}  # name of the result by name of the reference
        if os.path.isdir(self.results):
            for name in os.listdir(self.results):
                if name.endswith((".dyd", ".par")):
                    reference = reference_prefix + name[len(result_prefix):] if name.startswith(result_prefix) else name
                    pairs[reference] = name
        if os.path.isdir(self.references):
            for name in os.listdir(self.references):
                if name.endswith((".dyd", ".par")):
                    pairs[name] = result_prefix + name[len(reference_prefix):] if name.startswith(reference_prefix) else name
        if self.kind in (SECURITY_ANALYSIS, STEADY_STATE_AND_SECURITY_ANALYSIS):
            pairs["aggregatedResults.xml"] = "aggregatedResults.xml"
        return [self._pair(result, reference, compare_text) for reference, result in pairs.items()]

    def _output_pairs(self, outputs, reference_directory, final_state, constraints, lost_equipments):
        prefix = reference_directory + "/" if reference_directory else ""
        return [
            self._pair(final_state, prefix + "outputIIDM.xml", compare_iidm, "STEADYSTATE" in outputs),
            self._pair(constraints, prefix + "constraints.xml", compare_constraints, "CONSTRAINTS" in outputs),
            self._pair(lost_equipments, prefix + "lostEquipments.xml", compare_text, "LOSTEQ" in outputs),
        ]

    def _contingencies(self):
        contingencies = set()
        if os.path.isdir(self.references):
            contingencies.update(name for name in os.listdir(self.references) if os.path.isdir(os.path.join(self.references, name)))
        if os.path.isdir(self.results):
            # the results also contain directories that are not contingencies (constraints, timeLine...)
            contingencies.update(name for name in os.listdir(self.results) if os.path.isdir(os.path.join(self.results, name, "outputs")))
        return contingencies

    def _produced_outputs(self, release_outputs, is_security_analysis):
        """Outputs that the current build is supposed to produce (see Configuration::updateChosenOutput)"""
        if self.build_type in FULL_OUTPUTS_BUILD_TYPES:
            return frozenset(["STEADYSTATE", "CONSTRAINTS", "LOSTEQ"])
        if not os.path.isfile(self.config_path):
            return release_outputs
        with open(self.config_path, encoding="utf-8") as config_file:
            config = json.load(config_file).get("dfl-config", {})
        chosen_outputs = config.get("ChosenOutputs", [])
        if is_security_analysis:
            chosen_outputs = config.get("sa", {}).get("ChosenOutputs", chosen_outputs)
        return release_outputs.union(output.upper() for output in chosen_outputs)


def find_tests(tests_root, build_type):
    """All the tests that have results or references"""
    tests = []
    for kind in KINDS:
        root = os.path.join(tests_root, kind)
        names = set()
        for directory in (os.path.join(root, RESULTS_DIR), os.path.join(root, REFERENCE_DIR)):
            if os.path.isdir(directory):
                names.update(name for name in os.listdir(directory) if os.path.isdir(os.path.join(directory, name)))
        tests += [NrtTest(root, name, build_type) for name in sorted(names)]
    return tests
