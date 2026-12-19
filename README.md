# PDC Projects

Mini projects for the Parallel and Distributed Computing course, one for each
chapter of *Python Parallel Programming Cookbook, 2nd edition* (Giancarlo
Zaccone). The code is written for this course; it applies the ideas of each
chapter instead of repeating the book's listings.

| Chapter | Topic | Project |
|---|---|---|
| [01](Chapter01/implementation) | Getting started with parallel computing | Parallel vs serial calculator |
| [02](Chapter02/implementation) | Thread-based parallelism | Threaded pizza kitchen |
| [03](Chapter03/implementation) | Process-based parallelism | Exam results centre |
| [04](Chapter04/implementation) | Message passing (MPI) | Heat map simulation |
| [05](Chapter05/implementation) | Asynchronous programming | Async trip planner |
| [06](Chapter06/implementation) | Distributed Python | Distributed document service |
| [07](Chapter07/implementation) | Cloud computing | Food delivery in the cloud |
| [08](Chapter08/implementation) | Heterogeneous computing (GPU) | Image filter lab |
| [09](Chapter09/implementation) | Debugging and testing | Bank with a hidden bug |

## Setup

Python 3.11 or newer. In PowerShell, from this folder:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

Chapters 2, 3, 5, 7 and 9 need no extra packages. For the others, install the
packages listed in that chapter, for example:

```powershell
pip install -r Chapter04\implementation\requirements.txt
```

Run each project from inside its own `implementation` folder. Each README
lists the concepts used, the commands and how the result is checked.

## Tested on

Windows 11, Python 3.11, Intel CPU with 8 logical cores, Intel UHD Graphics 620.
The PyCUDA part of chapter 8 was **not** run, because it needs an NVIDIA GPU.
