# GitHub Setup Guide

## ✅ Lokal Git Repository er klar!

Dit projekt er nu versioneret med Git:
- ✅ Git initialiseret
- ✅ .gitignore oprettet (beskytter .env)
- ✅ README.md oprettet
- ✅ Første commit lavet (16 filer, 2475 linjer)

## 📋 Næste Trin: Push til GitHub

### Option 1: Opret via GitHub Website (Anbefalet)

1. **Gå til GitHub:**
   - Åbn https://github.com/new

2. **Opret repository:**
   - Repository name: `km24_gateway` (eller vælg selv)
   - Description: `Production-ready Flask gateway for KM24 API`
   - Vælg **Public** eller **Private**
   - ❌ **IKKE** vælg "Initialize with README" (vi har allerede en!)
   - Klik **Create repository**

3. **Kopier repository URL** fra næste side
   - Vil se ud som: `https://github.com/adamhvidt/km24_gateway.git`

4. **Kør disse kommandoer:**

```bash
cd /Users/adamh/Projects/km24_gateway

# Tilføj GitHub som remote (ERSTAT URL med din egen!)
git remote add origin https://github.com/adamhvidt/km24_gateway.git

# Push til GitHub
git push -u origin main
```

### Option 2: Opret via GitHub CLI (Hurtigere)

Hvis du har GitHub CLI installeret:

```bash
cd /Users/adamh/Projects/km24_gateway

# Login (hvis ikke allerede)
gh auth login

# Opret repository og push i én kommando
gh repo create km24_gateway --public --source=. --remote=origin --push

# Eller privat:
gh repo create km24_gateway --private --source=. --remote=origin --push
```

## 🔐 Vigtig Sikkerhedscheck

Før du pusher, verificer at .env IKKE er med:

```bash
git status
git ls-files | grep .env
# Skal returnere INTET (tom output)
```

✅ .env er allerede i .gitignore og er IKKE en del af commit!

## 📝 Efter Push

Når du har pushet, vil dit repository være tilgængeligt på:
```
https://github.com/DIT-BRUGERNAVN/km24_gateway
```

### Opdater README badges (valgfrit)

Tilføj til top af README.md:

```markdown
[![Deploy to Fly.io](https://img.shields.io/badge/Deploy-Fly.io-blueviolet)](https://km24-gateway.fly.dev/)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
```

## 🚀 Fremtidige Updates

Når du laver ændringer:

```bash
# Check status
git status

# Add ændringer
git add .

# Commit med besked
git commit -m "Din commit besked her"

# Push til GitHub
git push
```

## 📦 Clone til anden maskine

På en anden computer:

```bash
git clone https://github.com/DIT-BRUGERNAVN/km24_gateway.git
cd km24_gateway

# Opret .env fil (IKKE i git!)
cp .env.example .env
# Rediger .env med dine credentials

# Install dependencies
pip install -r requirements.txt

# Run
python3 km24_gateway_improved.py
```

## 🔧 Troubleshooting

### "Authentication failed"
- Brug Personal Access Token i stedet for password
- GitHub Settings → Developer settings → Personal access tokens → Generate new token
- Brug token som password når du pusher

### "Permission denied"
- Check at du ejer repository'et
- Eller brug SSH i stedet: `git@github.com:USERNAME/km24_gateway.git`

### Setup SSH (valgfrit, men anbefalet)

```bash
# Generate SSH key
ssh-keygen -t ed25519 -C "a@hvidt.net"

# Copy public key
cat ~/.ssh/id_ed25519.pub

# Add to GitHub: Settings → SSH keys → New SSH key
# Paste key and save

# Change remote to SSH
git remote set-url origin git@github.com:USERNAME/km24_gateway.git
```

## ✅ Checklist

- [ ] GitHub repository oprettet
- [ ] Remote added (`git remote add origin ...`)
- [ ] Kode pushet (`git push -u origin main`)
- [ ] Repository er tilgængeligt på GitHub
- [ ] README ser godt ud på GitHub
- [ ] .env er IKKE synlig (check repository files)

## 🎉 Færdig!

Dit projekt er nu på GitHub og kan:
- Deles med andre
- Clones til flere maskiner
- Version control
- Collaboration
- GitHub Actions (CI/CD)

---

**Næste trin:** Fortæl mig din GitHub URL når repository er oprettet!

