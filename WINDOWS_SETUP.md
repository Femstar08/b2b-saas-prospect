# Windows-Specific Setup Notes

## Python Command

On Windows, use `py` instead of `python`:

```powershell
# Check Python version
py --version

# Create virtual environment
py -m venv venv

# Activate virtual environment (PowerShell)
.\venv\Scripts\Activate.ps1

# Activate virtual environment (CMD)
venv\Scripts\activate.bat
```

## PowerShell Execution Policy

If you get an execution policy error when activating the venv:

```powershell
# Check current policy
Get-ExecutionPolicy

# If restricted, run this (as Administrator):
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## Common Issues

### "python is not recognized"
- Use `py` instead of `python`
- Or add Python to PATH during installation

### "Activate.ps1 cannot be loaded"
- Run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
- Or use CMD instead of PowerShell: `venv\Scripts\activate.bat`

### "link.exe not found" (when installing packages)
- This means you need Visual Studio Build Tools
- For this project, we use newer package versions with pre-built wheels, so this shouldn't be needed
- If you still see this, install: https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio-2022

