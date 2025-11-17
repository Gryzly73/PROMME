# Git Setup Guide for PROMME Project

This guide will help you initialize a Git repository for the PROMME video generation project.

## Prerequisites

- Git installed on your system
- GitHub/GitLab/Bitbucket account (optional, for remote repository)

## Step-by-Step Setup

### 1. Initialize Git Repository

Open terminal/command prompt in the project root directory (`PROMME/`) and run:

```bash
# Initialize git repository
git init

# Verify .gitignore exists
ls -la .gitignore  # On Windows: dir .gitignore
```

### 2. Configure Git (if not already done)

```bash
# Set your name and email (replace with your actual info)
git config user.name "Your Name"
git config user.email "your.email@example.com"

# Or set globally for all repositories
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

### 3. Verify .gitignore is Working

Check that sensitive files are ignored:

```bash
# Check what files would be committed (should NOT show .env, креды.txt, venv/)
git status

# If you see sensitive files, verify .gitignore is in the root directory
```

### 4. Create Initial Commit

```bash
# Stage all files (respecting .gitignore)
git add .

# Verify what will be committed (review carefully!)
git status

# Create initial commit
git commit -m "Initial commit: PROMME video generation project

- Core video generation scripts (ElevenLabs, HeyGen)
- Configuration templates
- Documentation and setup guides
- Environment setup scripts"
```

### 5. Create Remote Repository (Optional)

If you want to push to GitHub/GitLab:

#### Option A: GitHub

1. Create a new repository on GitHub (don't initialize with README)
2. Add remote and push:

```bash
# Add remote repository (replace with your URL)
git remote add origin https://github.com/yourusername/promme.git

# Or using SSH
git remote add origin git@github.com:yourusername/promme.git

# Push to remote
git branch -M main
git push -u origin main
```

#### Option B: GitLab

```bash
git remote add origin https://gitlab.com/yourusername/promme.git
git branch -M main
git push -u origin main
```

### 6. Verify Setup

```bash
# Check repository status
git status

# View commit history
git log --oneline

# Check remote (if added)
git remote -v
```

## Important Security Notes

### ✅ Files That ARE Committed:
- Source code (`*.py` files)
- Configuration templates (`env.example`)
- Documentation (`*.md` files)
- Requirements (`requirements.txt`)
- Setup scripts

### ❌ Files That Are NOT Committed (via .gitignore):
- `.env` files (contain API keys)
- `креды.txt` (credentials file)
- `venv/` (virtual environment)
- Generated videos/audio (`output/`, `*.mp4`, `*.mp3`)
- Cache files (`__pycache__/`, `*.pyc`)
- IDE settings (`.vscode/`, `.idea/`)

## Common Git Commands

### Daily Workflow

```bash
# Check status
git status

# Stage changes
git add <file>           # Stage specific file
git add .                # Stage all changes

# Commit changes
git commit -m "Description of changes"

# Push to remote
git push

# Pull latest changes
git pull
```

### Branching (Recommended for Development)

```bash
# Create and switch to new branch
git checkout -b feature/new-feature

# Or using newer syntax
git switch -c feature/new-feature

# List branches
git branch

# Switch branches
git checkout main
git switch main

# Merge branch
git checkout main
git merge feature/new-feature
```

### Viewing Changes

```bash
# See what changed
git diff

# See commit history
git log

# See file history
git log --follow <filename>
```

## Troubleshooting

### Issue: "Sensitive files are being tracked"

**Solution:**
```bash
# Remove from git cache (but keep local file)
git rm --cached креды.txt
git rm --cached config/.env

# Commit the removal
git commit -m "Remove sensitive files from tracking"

# Verify .gitignore includes these files
cat .gitignore | grep -E "(креды|\.env)"
```

### Issue: "Large files in repository"

**Solution:**
```bash
# Check repository size
git count-objects -vH

# Remove large files from history (use git-filter-repo or BFG)
# For example, if ffmpeg-8.0.tar.xz was committed:
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch ffmpeg-8.0.tar.xz" \
  --prune-empty --tag-name-filter cat -- --all
```

### Issue: "Need to update .gitignore"

**Solution:**
```bash
# Edit .gitignore, then:
git add .gitignore
git commit -m "Update .gitignore"
```

## Best Practices

1. **Never commit API keys**: Always use `.env` files and keep them in `.gitignore`
2. **Commit often**: Make small, logical commits with clear messages
3. **Use branches**: Work on features in separate branches
4. **Review before commit**: Always run `git status` before committing
5. **Write clear commit messages**: Describe what and why, not just what

## Example Commit Messages

```bash
# Good commit messages
git commit -m "Add avatar creation functionality"
git commit -m "Fix audio generation timeout issue"
git commit -m "Update README with API setup instructions"

# Bad commit messages (avoid these)
git commit -m "fix"
git commit -m "update"
git commit -m "changes"
```

## Next Steps

After setting up Git:

1. ✅ Verify `.gitignore` is working correctly
2. ✅ Make initial commit
3. ✅ Set up remote repository (optional)
4. ✅ Create `.env` file from `env.example` (locally, not committed)
5. ✅ Continue development with regular commits

---

**Remember**: If you accidentally commit sensitive data, immediately:
1. Rotate/regenerate all API keys
2. Remove sensitive files from Git history
3. Force push to remote (if already pushed)

For more help, see [Git Documentation](https://git-scm.com/doc)

