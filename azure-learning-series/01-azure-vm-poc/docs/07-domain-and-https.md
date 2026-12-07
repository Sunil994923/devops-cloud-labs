# 07 · Domain name and HTTPS/TLS

## 1. What is it?

- A **DNS name** maps a hostname to the VM's public IP. Azure gives one for free on any public IP: `<DNS_LABEL>.<region>.cloudapp.azure.com`. A custom domain (`app.example.com`) is optional and points at the same IP with an `A` record (or a `CNAME` to the Azure name).
- **TLS** (HTTPS) encrypts traffic and proves the server's identity with a **certificate** for that hostname. Caddy obtains and renews one automatically from Let's Encrypt (ACME protocol) when `PROXY_MODE=https`.

## 2. Why?

- Passwords, session cookies and uploads cross the internet in clear text over plain HTTP.
- Browsers restrict features on plain HTTP: `Secure` cookies are not stored, and the Clipboard API, service workers and geolocation need a "secure context". On `http://<IP>` you get login loops and broken "copy link" buttons.
- Certificates are issued for **names**, not bare IP addresses (from public CAs like Let's Encrypt). That's why HTTPS needs the DNS label.

## 3. How it works

```mermaid
sequenceDiagram
    participant C as Caddy (proxy)
    participant LE as Let's Encrypt
    participant B as Browser
    C->>LE: order certificate for azlab-sk-01.centralindia.cloudapp.azure.com
    LE->>C: HTTP-01 challenge: serve token at http://<name>/.well-known/acme-challenge/...
    LE->>C: GET :80 from the internet (NSG rule 320 must allow it)
    C-->>LE: token
    LE-->>C: certificate (90 days; Caddy renews automatically ~30 days before expiry)
    B->>C: https://<name> (443, NSG rule 330)
    C-->>B: TLS with the certificate → app
    B->>C: http://<name>
    C-->>B: 308 redirect to https://
```

**The port-80 trade-off.** Let's Encrypt validates from the public internet, so port **80 must be open to `Internet`**. Caddy serves only the ACME challenge and a redirect there. Port **443 can stay restricted to your IPs**: that's the design `03-nsg.sh` uses with `ENABLE_HTTPS=true`, and the same idea as "port 80 for redirect and renewal only" in production designs. If 80 is closed, issuance and renewal fail (unless you use the DNS-01 challenge, which needs a DNS provider API; out of scope here).

Certificates and the ACME account are stored in the `caddy_data` volume. **Keep that volume**: deleting it causes re-issuance, and Let's Encrypt rate-limits repeated issuance for the same name.

## 4. Real world

Certificates live in Key Vault and are bound to Application Gateway / Front Door (POC-2/4); internal traffic may be re-encrypted (end-to-end TLS); HSTS is preloaded; TLS 1.2+ only. Corporate domains use the organisation's CA or a commercial CA, and DNS is managed in Azure DNS.

## 5. Hands-on

**1. DNS label on the public IP** (if not set at creation):

```bash
# Cloud Shell / Git Bash
az network public-ip update -g rg-azlab-dev-cin -n pip-vm-azlab-dev-cin --dns-name azlab-sk-01
az network public-ip show   -g rg-azlab-dev-cin -n pip-vm-azlab-dev-cin --query dnsSettings.fqdn -o tsv
nslookup azlab-sk-01.centralindia.cloudapp.azure.com     # must return the VM's public IP
```

Portal: public IP resource → **Configuration** → DNS name label.

**2. Open 80 (Internet) and 443 (you):** set `ENABLE_HTTPS="true"` in `vars.env`, then `./03-nsg.sh` (it updates existing rules in place).

**3. Switch the proxy to HTTPS (VM):**

```bash
cd ~/azlab/01-azure-vm-poc
nano .env
#   PROXY_MODE=https
#   SITE_DOMAIN=azlab-sk-01.centralindia.cloudapp.azure.com
#   ACME_EMAIL=you@example.com          (expiry notices; use your real address)
#   PUBLIC_BASE_URL=https://azlab-sk-01.centralindia.cloudapp.azure.com
./ops/compose.sh up -d --wait --remove-orphans     # proxy is re-created with 80/443
./ops/compose.sh logs -f proxy                      # watch: "certificate obtained successfully"
./ops/deploy.sh                                     # also re-runs the smoke test over https
```

**4. Browser:** `https://azlab-sk-01.centralindia.cloudapp.azure.com`: padlock, certificate issued by Let's Encrypt.

**5. Close 8080** (no longer used): `az network nsg rule delete -g rg-azlab-dev-cin --nsg-name nsg-azlab-app-dev-cin -n allow-app-from-admin`.

**Custom domain (optional, costs a domain registration):** at your DNS provider create `app CNAME azlab-sk-01.centralindia.cloudapp.azure.com`, set `SITE_DOMAIN=app.example.com`, restart the proxy.

## 6. Expected output

```text
proxy-1 | {"level":"info","logger":"tls.obtain","msg":"acquiring lock","identifier":"azlab-sk-01.centralindia.cloudapp.azure.com"}
proxy-1 | {"level":"info","logger":"tls.issuance.acme.acme_client","msg":"trying to solve challenge","challenge_type":"http-01"}
proxy-1 | {"level":"info","logger":"tls.obtain","msg":"certificate obtained successfully","identifier":"azlab-sk-01..."}
```

```bash
curl -sI http://azlab-sk-01.centralindia.cloudapp.azure.com | head -2    # 308 Permanent Redirect → https
curl -s https://azlab-sk-01.centralindia.cloudapp.azure.com/health       # {"status":"ok",...}
```

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| Logs: `Timeout during connect (likely firewall problem)` | Port 80 not open to the internet | NSG rule 320 `80 from Internet` |
| `NXDOMAIN` / `no valid A records` | DNS label not set or typo in `SITE_DOMAIN` | `nslookup` the name; fix `.env` |
| `too many certificates already issued` | Rate limit after many re-issues (deleted `caddy_data`) | Wait (limits are per week); keep the `caddy_data` volume |
| `PROXY_MODE=https needs SITE_DOMAIN` | `compose.sh` check | Set `SITE_DOMAIN` and `ACME_EMAIL` |
| Browser works from the VM's network but times out from your PC on 443 | 443 rule source is not your current IP | `update-my-ip.sh` |
| Login works on HTTPS but not HTTP | Expected: `Secure` cookies need HTTPS | Use the HTTPS URL; set `PUBLIC_BASE_URL` to it |
| Certificate warning in browser | Still using the IP, or a staging certificate | Browse by the DNS name |
