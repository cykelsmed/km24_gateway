      # KM24 Gateway Deployment Guide

## 🎯 Formål

Din gateway skal være tilgængelig på internettet for at Claude kan bruge den.
Denne guide viser hvordan du deployer til **Fly.io** (gratis tier).

---

## 📋 Hvad du har brug for

1. **Fly.io account** (gratis)
   - Gå til: https://fly.io/app/sign-up
   - Ingen kreditkort påkrævet for gratis tier

2. **Fly CLI** installeret
   ```bash
   # macOS/Linux
   curl -L https://fly.io/install.sh | sh
   
   # Windows (PowerShell)
   powershell -Command "iwr https://fly.io/install.ps1 -useb | iex"
   ```

3. **Dine KM24 credentials** klar

---

## 🚀 Deployment (5 minutter)

### Trin 1: Login til Fly.io

```bash
fly auth login
```

Dette åbner en browser hvor du logger ind.

### Trin 2: Opret app

```bash
cd /path/to/gateway/folder
fly launch
```

**VIGTIGT:** Når den spørger:
- "Would you like to copy its configuration?" → **No**
- "Would you like to deploy now?" → **No** (vi skal først sætte secrets)

### Trin 3: Sæt environment variables (secrets)

```bash
# KM24 credentials
fly secrets set KM24_EMAIL="din@email.dk"
fly secrets set KM24_PASSWORD="dit_password"

# Gateway API key (generer en stærk nøgle)
fly secrets set GATEWAY_API_KEY="$(openssl rand -base64 32)"

# Vis den genererede nøgle (gem den!)
fly secrets list
```

**⚠️ GEM GATEWAY_API_KEY** - du skal bruge den i din Claude Skill!

### Trin 4: Deploy

```bash
fly deploy
```

Dette:
- Builder Docker image
- Uploader til Fly.io
- Starter applikationen
- Giver dig en URL: `https://km24-gateway.fly.dev`

### Trin 5: Test

```bash
# Health check (virker uden API key)
curl https://km24-gateway.fly.dev/health

# Test med API key
curl -H "X-API-Key: DIN_GATEWAY_KEY" \
  https://km24-gateway.fly.dev/modules
```

---

## 🔑 Brug i Claude Skill

Nu kan Claude kalde din gateway:

```bash
# I Claude's bash_tool
curl -H "X-API-Key: $GATEWAY_API_KEY" \
  https://km24-gateway.fly.dev/modules
```

Tilføj til din skill's `.env`:
```bash
GATEWAY_URL=https://km24-gateway.fly.dev
GATEWAY_API_KEY=din_genererede_nøgle
```

---

## 📊 Overvågning

### Se logs
```bash
fly logs
```

### Se status
```bash
fly status
```

### Se metrics
```bash
fly dashboard
```

### Se secrets (censored)
```bash
fly secrets list
```

---

## 🔧 Opdateringer

Når du har lavet ændringer i koden:

```bash
fly deploy
```

Det tager ~2 minutter.

---

## 💰 Omkostninger

**Fly.io gratis tier inkluderer:**
- 3 shared-cpu VMs (1GB RAM hver)
- 160GB bandwidth/måned
- Persistent storage (3GB)

Din gateway bruger minimal resourcer:
- ~50MB RAM
- ~1GB bandwidth/måned (afhænger af brug)
- Ingen storage

**= Helt gratis** for normal brug! 🎉

---

## 🛡️ Sikkerhed

### Rate Limiting
Gateway'en har indbygget rate limiting:
- 200 requests/time
- 50 requests/minut

### API Key Rotation
Hvis din nøgle bliver kompromitteret:

```bash
# Generer ny nøgle
fly secrets set GATEWAY_API_KEY="$(openssl rand -base64 32)"

# Hent den nye (gem den!)
fly secrets list

# Opdater din skill's .env fil
```

### IP Whitelist (valgfri)
Hvis du vil begrænse til kun Claude's IP-range, kontakt mig.

---

## 🐛 Troubleshooting

### Gateway svarer ikke
```bash
fly status  # Check om den kører
fly logs    # Se fejl
```

### Authentication fejler
```bash
# Check secrets
fly secrets list

# Test manuelt
curl -X POST https://km24.dk/api/token/pair \
  -H "Content-Type: application/json" \
  -d '{"email":"din@email.dk","password":"dit_password"}'
```

### Rate limiting problemer
Hvis Claude rammer rate limits for ofte:

1. **Øg limits** i `km24_gateway_improved.py`:
   ```python
   default_limits=["500 per hour", "100 per minute"]
   ```

2. **Re-deploy**:
   ```bash
   fly deploy
   ```

### Gateway er langsom
Hvis requests tager >5 sekunder:

1. **Check KM24 API** - måske det er deres performance
2. **Øg timeout** i koden:
   ```python
   def km24_request(..., timeout=60):  # Fra 30 til 60 sek
   ```
3. **Upgrade til større VM** (koster penge):
   ```bash
   fly scale vm shared-cpu-2x
   ```

---

## 🔄 Alternative Deployment Options

### Railway.app (også gratis tier)
1. Gå til https://railway.app
2. "New Project" → "Deploy from GitHub"
3. Vælg din repo
4. Tilføj environment variables
5. Deploy!

### Render.com (gratis tier)
1. Gå til https://render.com
2. "New Web Service"
3. Connect GitHub
4. Sæt env vars
5. Deploy!

### Google Cloud Run (gratis tier: 2M requests/måned)
Mere kompleks setup, men kraftfuld.

---

## 📝 Næste Skridt

Nu hvor din gateway kører:

1. ✅ Test alle endpoints
2. ✅ Opdater din Claude Skill med gateway URL
3. ✅ Test skill'en end-to-end
4. ✅ Overvåg logs første dag
5. ✅ Gem GATEWAY_API_KEY sikkert (1Password, etc.)

---

## 🆘 Support

Problemer? Check:
1. Gateway logs: `fly logs`
2. Gateway status: `fly status`
3. Health endpoint: `curl https://din-gateway.fly.dev/health`
4. KM24 API status: Test direkte fra terminal

---

**Din gateway URL:** `https://km24-gateway.fly.dev`  
**Status page:** `https://km24-gateway.fly.dev/`  
**Health check:** `https://km24-gateway.fly.dev/health`

God fornøjelse! 🚀
