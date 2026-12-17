# Deployment Template for the home-server Host

This directory contains a reusable deployment template for static sites on the owner's home server (`home-server`).

## What's Included

- **Dockerfile**: Multi-stage build (Node.js → nginx:alpine) for static sites. Includes notes for switching to SSR.
- **nginx.conf**: Production-ready nginx config with gzip, caching, and security headers.
- **docker-compose.yml**: Single-service setup with placeholders for site slug and port.
- **.github/workflows/deploy.yml**: GitHub Actions pipeline for auto-deploy on push to `main`.
- **cloudflare-tunnel.md**: Step-by-step guide to expose the site via Cloudflare Tunnel.

## Deploying a New Site

### 1. Copy Template to Your Project

```bash
cp -r <kc-ui:guidelines skill dir>/references/pipeline/deploy/* /path/to/your/project/
```

### 2. Replace Placeholders

Search and replace in all files:

- `{{SITE_SLUG}}`: A short, URL-safe name (e.g., `demo-site`, `portfolio`)
- `{{PORT}}`: An available port on `home-server`

List the ports already in use on the host (`ss -ltn`) and choose a free one (e.g., in the 81xx range).

### 3. Configure GitHub Secrets

In your GitHub repo, go to **Settings > Secrets and variables > Actions** and add:

- `TS_OAUTH_CLIENT_ID`: Tailscale OAuth client ID for GitHub Actions
- `TS_OAUTH_SECRET`: Tailscale OAuth secret
- `DEPLOY_SSH_KEY`: Private SSH key (public key must be in `~/.ssh/authorized_keys` on `home-server`)
- `DEPLOY_HOST`: `<host>` (the Tailscale IP of `home-server`)
- `DEPLOY_USER`: `<user>`

### 4. Initial Setup on Server

SSH into `home-server` and prepare the project directory:

```bash
ssh <user>@<host>
cd ~
git clone https://github.com/<github-user>/{{SITE_SLUG}}.git
cd {{SITE_SLUG}}
```

Ensure Docker and docker-compose are installed:

```bash
docker --version
docker compose version
```

### 5. Configure Cloudflare Tunnel

Follow the instructions in `cloudflare-tunnel.md` to add a tunnel ingress rule for `{{SITE_SLUG}}.<domain> → http://localhost:{{PORT}}`.

### 6. Push to Main

Commit and push to the `main` branch. GitHub Actions will:

1. Connect to Tailscale
2. SSH into `home-server`
3. Pull the latest code
4. Run `docker compose up -d --build`

### 7. Verify Deployment

Visit `https://{{SITE_SLUG}}.<domain>` to see the deployed site.

## Switching to SSR (Astro, Next.js, etc.)

If your site requires server-side rendering:

1. Update `Dockerfile`: Replace Stage 2 with the Node.js runtime (see comments in the file).
2. Update `docker-compose.yml`: Adjust the port mapping to match your SSR port (e.g., `3000`).
3. Update `nginx.conf`: Not needed for SSR; remove or replace with a reverse proxy config if needed.

## Troubleshooting

- **Build fails in GitHub Actions:** Check logs for missing dependencies or incorrect build commands.
- **Container exits immediately:** Check `docker logs {{SITE_SLUG}}` on `home-server` for errors.
- **Site not accessible:** Verify Cloudflare Tunnel config and ensure the container is running (`docker ps`).
- **502/503 errors:** Container may be down or port mismatch. Check `docker-compose.yml` and tunnel config.

## Notes

- Never hardcode secrets in code or Dockerfiles. Use `.env` files (not committed) or GitHub Secrets.
- Always test locally with `docker compose up --build` before pushing to main.
- For persistence (e.g., SQLite, uploads), uncomment the `volumes` section in `docker-compose.yml`.

## Stack

- **Build:** Node.js 20 + npm
- **Serve:** nginx:alpine (for static) or Node.js (for SSR)
- **Deploy:** GitHub Actions + Tailscale + SSH
- **Tunnel:** Cloudflare Tunnel (TLS termination, DNS, DDoS protection)
- **Server:** Ubuntu + Docker on `home-server` (reached over Tailscale)
