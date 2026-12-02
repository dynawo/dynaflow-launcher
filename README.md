<!--
    Copyright (c) 2022, RTE (http://www.rte-france.com)
    See AUTHORS.txt
    All rights reserved.
    This Source Code Form is subject to the terms of the Mozilla Public
    License, v. 2.0. If a copy of the MPL was not distributed with this
    file, you can obtain one at http://mozilla.org/MPL/2.0/.
    SPDX-License-Identifier: MPL-2.0

    This file is part of Dynawo, a hybrid C++/Modelica open source suite
    of simulation tools for power systems.
-->

# Dynaflow-launcher

[![Build Status](https://github.com/dynawo/dynaflow-launcher/workflows/CI/badge.svg)](https://github.com/dynawo/dynaflow-launcher/actions)
[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=dynawo_dynaflow-launcher&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=dynawo_dynaflow-launcher)
[![Coverage](https://sonarcloud.io/api/project_badges/measure?project=dynawo_dynaflow-launcher&metric=coverage)](https://sonarcloud.io/summary/new_code?id=dynawo_dynaflow-launcher)
[![MPL-2.0 License](https://img.shields.io/badge/license-MPL_2.0-blue.svg)](https://www.mozilla.org/en-US/MPL/2.0/)

**Dynaflow-launcher** is a utility tool used to easily run [Dynaflow](https://dynawo.github.io/tools/dynaflow) starting from a minimal set of inputs.

It provides the following possibilities:
- **Unitary simulations**: computation of the steady-state solution on a given network (IIDM format) with Dynaflow;
- **Systematic analysis**: assessment of the stability of a single base network subject to different events;

Dynaflow-launcher depends on the [core dynawo libraries of Dyna&omega;o](https://github.com/dynawo/dynawo)
and [Dyna&omega;o algorithms](https://github.com/dynawo/dynawo-algorithms).

## Get involved!
Dynaflow-launcher is an open-source project and as such, questions, discussions, feedbacks and more generally any form of contribution are very welcome and greatly appreciated! For further information about contributing guidelines, please refer to the [contributing documentation](https://github.com/dynawo/.github/blob/master/CONTRIBUTING.md).

## Supported platforms

Dynaflow-launcher is tested on:
- **Linux**: Oracle Linux 8, Debian and Ubuntu based distributions. Provided that you can install system packages, there should be no problem on any other Linux distribution;
- **Windows**: Windows 10/11 with Visual Studio 2022.

## Dynaflow-launcher Distribution

You can download a pre-built Dynaflow-launcher release to start testing it. Pre-built releases are available for **Linux** and **Windows**:
- [Linux](https://github.com/dynawo/dynaflow-launcher/releases/download/v1.8.0/DynaFlowLauncher_Linux_v1.8.0.zip)
- [Windows](https://github.com/dynawo/dynaflow-launcher/releases/download/v1.8.0/DynaFlowLauncher_Windows_v1.8.0.zip)

### Linux Requirements for Distribution

- Compilers: C and C++ ([gcc](https://www.gnu.org/software/gcc/) or [clang](https://clang.llvm.org/)), C++11 compatible for C++ standard
- Python3
- Binary utilities: [curl](https://curl.se/) and unzip
- [CMake](https://cmake.org/)

**Note** For Python you need to have the `python` command available in your PATH. If you don't have one, you can use an environment variable to point to your Python version with `export DYNAWO_PYTHON_COMMAND="python3"`.

You can install the dependencies with:

``` bash
$> apt install -y g++ unzip curl python3 # Debian/Ubuntu
$> dnf install -y gcc-c++ unzip curl python3 # Oracle Linux
```

### Windows Requirements for Distribution

- Runtime to be installed as administrator [Microsoft MPI v10.1.2](https://www.microsoft.com/en-us/download/details.aspx?id=100593)

``` batch
> msmpisetup
```

### Using a distribution

#### Linux

You can launch the following commands to download and test the latest distribution:

``` bash
$> curl -L $(curl -s -L -X GET https://api.github.com/repos/dynawo/dynaflow-launcher/releases/latest | grep "DynaFlowLauncher_Linux" | grep url | cut -d '"' -f 4) -o DynaflowLauncher_Linux_latest.zip
$> unzip DynaflowLauncher_Linux_latest.zip
$> cd dynaflow-launcher
$> ./dynaflow-launcher.sh help
```

#### Windows

Download the zip of the distribution and unzip it somewhere. Then open either `Command Prompt` or `x64 Native Tools Command Prompt for VS2022` and use cd to go into the directory you previously unzipped. You should see a dynaflow-launcher.cmd file at the top of the folder. You can then launch:

``` batch
> dynaflow-launcher help
```

## Building Dynaflow-launcher on Linux

### Dyna&omega;o deploy

To build Dynaflow-launcher, you must first deploy the [Dyna&omega;o library](https://github.com/dynawo/dynawo).

``` bash
$> ./myEnvDynawo.sh build-all
$> ./myEnvDynawo.sh deploy
```

This command creates a deploy folder in ${DYNAWO_HOME}.
The path to dynawo deploy is then the path to the subdirectory `dynawo` in the deploy folder. It is generally similar to:

``` bash
PATH_TO_DYNAWO_DEPLOY=${DYNAWO_HOME}/deploy/<COMPILER><COMPILER_VERSION>/shared/dynawo/ # for example deploy/gcc8/shared/dynawo/
```
### Dyna&omega;o-algorithms deploy

The [Dyna&omega;o Algorithms library](https://github.com/dynawo/dynawo-algorithms) must also be deployed:

``` bash
$> ./myEnvDynawoAlgorithms.sh build
$> ./myEnvDynawoAlgorithms.sh deploy
```

The latter command creates a deploy folder in ${DYNAWO_ALGORITHMS_HOME}.
The path to dynawo-algorithms deploy is then the path to the subdirectory `dynawo-algorithms` in the deploy folder. It is generally similar to:

``` bash
PATH_TO_DYNAWO_ALGORITHMS_DEPLOY=${DYNAWO_ALGORITHMS_HOME}/deploy/<COMPILER><COMPILER_VERSION>/dynawo-algorithms/ # for example deploy/gcc8/dynawo-algorithms/
```
### Dynaflow-launcher

To build Dynaflow-launcher you need to clone the repository and launch the following commands in the source code directory, it will create a `myEnvDFL.sh` file that will be your personal entrypoint to launch DFL and configure some options.

``` bash
$> git clone https://github.com/dynawo/dynaflow-launcher
$> cd dynaflow-launcher
$> echo '#!/bin/bash

# Required
export DYNAFLOW_LAUNCHER_HOME=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# Variables used to build Dynaflow-launcher
export DYNAWO_HOME=<PATH_TO_DYNAWO_DEPLOY>
export DYNAWO_ALGORITHMS_HOME=<PATH_TO_DYNAWO_ALGORITHMS_DEPLOY>
export DYNAFLOW_LAUNCHER_BUILD_TYPE=Release

# Optional
# export DYNAFLOW_LAUNCHER_LOCALE=en_GB
# export DYNAFLOW_LAUNCHER_CMAKE_GENERATOR=Ninja # default is Unix Makefiles
# export DYNAFLOW_LAUNCHER_PROCESSORS_USED=8 # default 1
# export DYNAFLOW_LAUNCHER_BUILD_TESTS=OFF # default ON
# export DYNAFLOW_LAUNCHER_LOG_LEVEL=INFO # default INFO: can be DEBUG, INFO, WARN, ERROR
# export DYNAFLOW_LAUNCHER_BROWER=firefox # browser command used to visualize test coverage. default: firefox

# Optional external links : optional variable used at runtime to use additional iidm extension
# export DYNAWO_IIDM_EXTENSION=<PATH_TO_IIDM_EXTENSIONS_LIBRARY>

# Run
$DYNAFLOW_LAUNCHER_HOME/scripts/envDFL.sh $@' > myEnvDFL.sh
$> chmod +x myEnvDFL.sh
```

Then update the path "PATH_TO_DYNAWO_DEPLOY" in the file to your deployed installation of Dyna&omega;o, as well as the path "PATH_TO_DYNAWO_ALGORITHMS_DEPLOY", and then launch the following command:
``` bash
$> ./myEnvDFL.sh build-user
```

All commands described in the rest of this README are accessible through this script. To access all options of the script myEnvDFL.sh, type:
``` bash
$> ./myEnvDFL.sh help
```

## Build and use Dynaflow-launcher on Windows

### Requirements

- SDK to be installed as administrator [Microsoft MPI v10.1.2](https://www.microsoft.com/en-us/download/details.aspx?id=100593)

``` batch
> msmpisdk.msi
```

### Build

Open `x64 Native Tools Command Prompt for VS2022` and run the following commands (don't forget to adjust the path to the Dyna&omega;o deploy folder in the DYNAWO_HOME define and the path to the Dyna&omega;o-Algorithms deploy folder in the DYNAWO_ALGORITHMS_HOME define):

``` batch
> git config --global core.eol lf
> git config --global core.autocrlf input
> md dynawo-project
> cd dynawo-project
> git clone https://github.com/dynawo/dynaflow-launcher
> cd dynaflow-launcher
> cmake -S . -B b -DUSE_MPI=YES -DCMAKE_INSTALL_PREFIX=../dfl-i -DDYNAWO_ALGORITHMS_HOME=../deploy/dynawo-algorithms -DDYNAWO_HOME=../deploy/dynawo -DDYNAFLOW_LAUNCHER_THIRD_PARTY_DIR=. -G "NMake Makefiles" -Wno-dev
> cmake --build b --target install
```

**Warning** We try to limit as far as possible the name of the build and install folders (for example dfl-i instead of dynaflow-launcher-install) because of Windows limitation of length of path for folders. We know it causes problems and the only solution is to install Dynaflow-launcher in a shorter length directory path.

**Warning** Only the build directory (b) can be located in the `dynaflow-launcher` folder, the install (dfl-i) folder should be located outside to avoid problems with CMake.

### Command utility

A command file `dynaflow-launcher.cmd` (similar to myEnvDFL.sh or dynaflow-launcher.sh) is available:
* from build environment: use `scripts\dynaflow-launcher`
* from installation or deploy or distribution folder: use `dynaflow-launcher`

```
usage: dynaflow-launcher [VERBOSE] [DEBUG] [HELP | <command>]

HELP command displays this message.
Add VERBOSE option to echo environment variables used.
All commands are run in Release mode by default. Add DEBUG option to turn in Debug mode.

These are commands used by end-user:
  N   <network> <config>                              Run steady state simulation
  SA  <network> <config> <contingencies> [<nbprocs>]  Run systematic analysis
  NSA <network> <config> <contingencies> [<nbprocs>]  Run steady state simulation followed by systematic analysis
  version                                             Print dynaflowLauncher version

where <network> is the path of IIDM network file
      <config> is the path of DFL configuration file (JSON format)
      <contingencies> is the path of SA contingencies file (JSON format)
      <nbprocs> is the optional number of MPI processes to use for SA (default 1)

These are commands used by developer only:
  build [<install_dir>]           Build, install and deploy dynaflowLauncher
  [SHOW] tests [<unit_test>]      Build and run unit tests or a specific unit test (option SHOW lists available unit tests)
  clean                           Clean build directory
```

Not all options are available depending on whether the utility is run from the build environment or the installation/deployment/distribution folder.

The utility tries to guess some environment variables from context and set other to default values (please set it to another value if not correct):
```
  DYNAWO_HOME=<found_in_distribution_or_in_a_known_place_for_deployment>
  DYNAWO_USE_XSD_VALIDATION=false
  DYNAWO_ALGORITHMS_HOME=<found_in_distribution_or_in_a_known_place_for_deployment>
  DYNAFLOW_LAUNCHER_HOME=<found_in_a_known_place_for_building_environment>
  DYNAFLOW_LAUNCHER_LOCALE=en_GB
  DYNAFLOW_LAUNCHER_LOG_LEVEL=INFO
  DYNAWO_PYTHON_COMMAND=python
```
Then the utility automatically sets all other environment variables based on the commandline, above variables and context.

## Run steady-state simulation
To run Dynaflow-launcher, you can use the script myEnvDFL.sh with the "launch" option:
```bash
$> ./myEnvDFL.sh launch <network> <config>
```
where network is the path to the network file (IIDM) and config the path to the configuration file.

## Run systematic analysis
To run a systematic analysis with Dynaflow-launcher, you can use the script myEnvDFL.sh with the "launch-sa" option:
```bash
$> ./myEnvDFL.sh launch-sa <network> <config> <contingencies>
```
where network is the path to the network file (IIDM), config the path to the configuration file and contingencies the path to the contingency file (json).

## Run steady-state simulation automatically followed by a systematic analysis
To run a steady-state simulation automatically followed by a systematic analysis with Dynaflow-launcher, you can use the script myEnvDFL.sh with the "launch-nsa" option:
```bash
$> ./myEnvDFL.sh launch-nsa <network> <config> <contingencies>
```
where network is the path to the network file (IIDM), config the path to the configuration file and contingencies the path to the contingency file (json).

## Testing
Dynaflow-launcher testing relies on cmake tests.

You can use the script myEnvDFL.sh with the "tests" option. Dynaflow-launcher must be compiled.

```bash
$> ./myEnvDFL.sh tests
```

For MAIN, MAIN_SA and MAIN_NSA tests, which are composed of complete Dyna&omega;o simulations, and for the .par and .dyd files of OUTPUTS unit tests, the references can be updated with the results of the last execution of the tests, using the script myEnvDFL.sh
```bash
$> ./myEnvDFL.sh update-references --dry-run                  # only print what would be done
$> ./myEnvDFL.sh update-references                            # update all the references
$> ./myEnvDFL.sh update-references main_sa/launch             # update the references of one test
$> ./myEnvDFL.sh update-references 'main*/launch_*'           # update the references of several tests
$> ./myEnvDFL.sh update-references --create main/my_new_test  # also create the missing references
```

The tests must have been run with a Debug or Coverage build, as a Release build does not produce all the files that have a reference. With the option `--partial`, a Release build updates the references of the files it produces and lists the other ones.

References are never removed by this command.

## Coverage
Coverage analysis is based on ctest.
Outputs are gcov and lcov reports.

You can use the script myEnvDFL.sh with the "build-tests-coverage" option.

```bash
$> ./myEnvDFL.sh build-tests-coverage
```

## Development standard
### Check style
The check style, based on Dynawo's, is based on a [clang-format file](https://clang.llvm.org/docs/ClangFormatStyleOptions.html) using [clang-format](https://clang.llvm.org/docs/ClangFormat.html).

The check style is checked:
- before committing. This check is performed by hooks. This hook is installed automatically when using the script myEnvDFL.sh with any option. The commit will be refused if formatting was not applied to the committed file.
- at compilation: coding style is applied on all modified files (git POV).

### SCM
git commits have a standard pattern, similar to the one in Dynawo core. This pattern can be checked by hooks.
This hook is installed automatically when using the script myEnvDFL.sh with any option.

## Dynaflow-launcher Documentation
You can download Dynaflow-launcher documentation [here](https://github.com/dynawo/dynaflow-launcher/releases/latest/download/DynaflowLauncherDocumentation.pdf).

## Quoting Dyna&omega;o

If you use Dyna&omega;o, Dyna&omega;o-algorithms or Dynaflow-launcher in your work or research, it is not mandatory but we kindly ask you to quote the following paper in your publications or presentations:

A. Guironnet, M. Saugier, S. Petitrenaud, F. Xavier, and P. Panciatici, “Towards an Open-Source Solution using Modelica for Time-Domain Simulation of Power Systems,” 2018 IEEE PES Innovative Smart Grid Technologies Conference Europe (ISGT-Europe), Oct. 2018.

## License

Dynaflow-launcher is licensed under the terms of the Mozilla Public License, v. 2.0. If a copy of the MPL was not distributed with this file, you can obtain one at http://mozilla.org/MPL/2.0. You can also see the [LICENSE](LICENSE.txt) file for more information.

## Third parties

In addition to the third parties of [Dyna&omega;o](https://github.com/dynawo/dynawo#license) and [Dyna&omega;o-algorithms](https://github.com/dynawo/dynawo-algorithms#third-parties), Dynaflow-launcher is using some external libraries to run simulations:
* on Linux (downloaded and built during the build process if not found on the system):
  * [MPICH](https://www.mpich.org/), an implementation of the Message Passing Interface (MPI) standard distributed under a BSD-like license. Dynaflow-launcher is currently using the version 3.4.2.
* on Windows (to be installed before the build process):
  * [MS-MPI](https://learn.microsoft.com/en-us/message-passing-interface/microsoft-mpi), a Microsoft implementation of the Message Passing Interface standard distributed under the MIT license. Dynaflow-launcher is currently using the version 10.1.2.

In addition to these libraries needed for the simulation process, Dynaflow-launcher uses [cpplint](https://github.com/cpplint/cpplint), a tool used during the compilation process to ensure that the C++ files follow the Google's C++ style.

## Maintainers

Dynaflow-launcher is currently maintained by the following people in RTE:

* Gilles Aouizerate, [gilles.aouizerate@rte-france.com](mailto:gilles.aouizerate@rte-france.com)
* Marco Chiaramello, [marco.chiaramello@rte-france.com](mailto:marco.chiaramello@rte-france.com)
* Julien De Sloovere, [julien.desloovere@rte-france.com](mailto:julien.desloovere@rte-france.com)
* Joy El-Feghali, [joy.elfeghali@rte-france.com](mailto:joy.elfeghali@rte-france.com)
* Baptiste Letellier, [baptiste.letellier@rte-france.com](mailto:baptiste.letellier@rte-france.com)
* Sylvestre Prabakaran, [sylvestre.prabakaran@rte-france.com](mailto:sylvestre.prabakaran@rte-france.com)
* Florentine Rosiere, [florentine.rosiere@rte-france.com](mailto:florentine.rosiere@rte-france.com)
* Thibaut Vermeulen, [thibaut.vermeulen@rte-france.com](mailto:thibaut.vermeulen@rte-france.com)

In case of questions or issues, you can also send an e-mail to [rte-dynawo@rte-france.com](mailto:rte-dynawo@rte-france.com).

## Links

For more information about Dyna&omega;o, Dyna&omega;o-algorithms and Dynaflow-launcher:

* Consult [Dyna&omega;o website](https://dynawo.github.io)
* Contact us at [rte-dynawo@rte-france.com](mailto:rte-dynawo@rte-france.com)
