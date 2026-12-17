# Cloudflare Tunnel Setup for {{SITE_SLUG}}

This guide explains how to expose the deployed site via Cloudflare Tunnel on `{{SITE_SLUG}}.<domain>`.

## Prerequisites

- Site is deployed on `home-server` and accessible at `http://localhost:{{PORT}}`
- SSH access to `home-server` (`ssh <user>@<host>`)
- Cloudflared tunnel already configured (managed via systemd)

## Steps

### 1. SSH into the server

```bash
ssh <user>@<host>
```

### 2. Edit Cloudflare tunnel config

```bash
sudo nano /etc/cloudflared/config.yml
```

### 3. Add ingress rule BEFORE the catch-all

**IMPORTANT:** The catch-all rule (`- service: http_status:404`) must ALWAYS be last. Insert your new rule above it.

Example:

```yaml
tunnel: <your-tunnel-id>
credentials-file: /etc/cloudflared/credentials.json

ingress:
  # ... existing rules ...
  
  # NEW RULE - add this BEFORE catch-all
  - hostname: {{SITE_SLUG}}.<domain>
    service: http://localhost:{{PORT}}
  
  # CATCH-ALL - must always be last
  - service: http_status:404
```

### 4. Restart cloudflared

```bash
sudo systemctl restart cloudflared
```

### 5. Verify status

```bash
sudo systemctl status cloudflared
```

Check for errors in the logs. If successful, `{{SITE_SLUG}}.<domain>` should now route to your site.

### 6. Test the site

Open `https://{{SITE_SLUG}}.<domain>` in a browser. You should see the deployed site.

## Troubleshooting

- **503 Bad Gateway:** Container may not be running. Check `docker ps` on the server.
- **404:** Tunnel rule not recognized. Verify YAML syntax and restart cloudflared.
- **Connection timeout:** Port mismatch. Verify `{{PORT}}` in `docker-compose.yml` matches the tunnel config.

## DNS (optional)

Cloudflare Tunnel auto-creates a CNAME record for the hostname. If it doesn't appear in Cloudflare DNS, add it manually:

- Type: `CNAME`
- Name: `{{SITE_SLUG}}`
- Target: `<tunnel-id>.cfargotunnel.com`
- Proxy: Enabled (orange cloud)

## Zero Trust (optional)

To add authentication (e.g., email verification), create an Access Policy in Cloudflare Zero Trust:

1. Go to **Access > Applications**
2. Add application: `{{SITE_SLUG}}.<domain>`
3. Create policy (e.g., email ends with `@gmail.com`)
4. Save

**Note:** For public sites, skip Zero Trust — it will block anonymous visitors.
