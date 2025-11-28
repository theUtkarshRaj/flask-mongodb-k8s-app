# GitHub Upload Instructions

Your local Git repository is ready! Follow these steps to upload to GitHub:

## Step 1: Create a GitHub Repository

1. Go to [GitHub.com](https://github.com) and sign in
2. Click the **"+"** icon in the top right → **"New repository"**
3. Repository name: `flask-mongodb-kubernetes` (or any name you prefer)
4. Description: `Flask + MongoDB Kubernetes deployment assignment`
5. Choose **Public** or **Private**
6. **DO NOT** initialize with README, .gitignore, or license (we already have these)
7. Click **"Create repository"**

## Step 2: Connect and Push

After creating the repository, GitHub will show you commands. Use these:

### Option A: Using HTTPS (Recommended)

```powershell
cd "C:\Users\UTKARSH RAJ\Desktop\FarAlpha Assignment\flask-mongodb-app"

# Add the remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/flask-mongodb-kubernetes.git

# Rename branch to main if needed
git branch -M main

# Push to GitHub
git push -u origin main
```

### Option B: Using SSH (If you have SSH keys set up)

```powershell
cd "C:\Users\UTKARSH RAJ\Desktop\FarAlpha Assignment\flask-mongodb-app"

# Add the remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin git@github.com:YOUR_USERNAME/flask-mongodb-kubernetes.git

# Rename branch to main if needed
git branch -M main

# Push to GitHub
git push -u origin main
```

## Step 3: Authentication

If using HTTPS, you'll be prompted for:
- **Username**: Your GitHub username
- **Password**: Use a **Personal Access Token** (not your GitHub password)

### How to create a Personal Access Token:
1. GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token (classic)"
3. Give it a name (e.g., "Flask Assignment")
4. Select scopes: Check **"repo"** (full control of private repositories)
5. Click "Generate token"
6. **Copy the token immediately** (you won't see it again)
7. Use this token as your password when pushing

## Quick Command Reference

```powershell
# Check current status
git status

# View remote repositories
git remote -v

# Push changes (after initial setup)
git push

# Pull latest changes
git pull
```

## Troubleshooting

**If you get "remote origin already exists":**
```powershell
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/flask-mongodb-kubernetes.git
```

**If you need to update the remote URL:**
```powershell
git remote set-url origin https://github.com/YOUR_USERNAME/flask-mongodb-kubernetes.git
```

**If branch name is "master" instead of "main":**
```powershell
git branch -M main
git push -u origin main
```

## Your Repository is Ready!

All files are committed locally. Just follow Step 1 and Step 2 above to upload to GitHub.


