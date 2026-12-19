# PDC Projects

Mini projects for my Parallel and Distributed Computing course. There is one
project per chapter of *Python Parallel Programming Cookbook* (2nd edition,
Giancarlo Zaccone).

| Chapter | Topic | Project |
|---|---|---|
| [01](Chapter01/implementation) | Introduction | Parallel vs serial calculator |
| [02](Chapter02/implementation) | Threads | Pizza kitchen |
| [03](Chapter03/implementation) | Processes | Exam results centre |
| [04](Chapter04/implementation) | MPI | Heat map simulation |
| [05](Chapter05/implementation) | Async programming | Trip planner |
| [06](Chapter06/implementation) | Distributed Python | Document service |
| [07](Chapter07/implementation) | Cloud computing | Food delivery app |
| [08](Chapter08/implementation) | GPU computing | Image filter |
| [09](Chapter09/implementation) | Debugging and testing | Bank with a bug |

## How to run

You need Python 3.11 or newer. In PowerShell:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

Chapters 4, 6 and 8 have a `requirements.txt` to install first, and chapter 1
needs NumPy and Jupyter. The rest only use the standard library (chapter 7 also
uses Docker). Go into the `implementation` folder of a chapter and follow its
README.

Everything was run on Windows 11 with Python 3.11, except the CUDA code in
chapter 8, because that needs an NVIDIA GPU.
