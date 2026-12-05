# adambrookins.com

Personal landing page — static HTML/CSS, hosted on GitHub Pages.

## Deployment

### 1. Create the GitHub repo

Create a public repo named `adambrookins.com` (or any name) on GitHub.

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/adambrookins/adambrookins.com.git
git push -u origin main
```

### 2. Enable GitHub Pages

In the repo on GitHub: **Settings → Pages → Source → Deploy from branch → `main` / `/ (root)`**

### 3. DNS (Cloudflare)

DNS for `adambrookins.com` is managed in **Cloudflare**, not GoDaddy — the
nameservers are `salvador.ns.cloudflare.com` and `macy.ns.cloudflare.com`.
The apex is proxied through Cloudflare (it resolves to Cloudflare IPs, not
the GitHub Pages A records).

Records live at: Cloudflare → `adambrookins.com` → DNS → Records.

### 4. Adding a sub-project

GitHub Pages allows one custom domain per repo, so each subdomain needs its
own repo. For a new sub-project (e.g., `project.adambrookins.com`):

1. Create a new GitHub repo for that project
2. Add a `CNAME` file containing `project.adambrookins.com`
3. Enable GitHub Pages on that repo (`main` / root)
4. In Cloudflare, add `CNAME  project → adambrookins.github.io`, **proxy set
   to DNS only (grey cloud)**. Proxied, Cloudflare intercepts GitHub's
   HTTP-01 challenge and the TLS certificate never issues.
5. Once the cert is issued, turn on **Enforce HTTPS** in the repo's Pages
   settings. You can enable the proxy afterward if you want it.
6. Add a card to `index.html` on this site

Live sub-projects:

| Subdomain | Repo / Source |
|-----------|---------------|
| `resume.adambrookins.com` | [resume.adambrookins.com](https://github.com/adambrookins/resume.adambrookins.com) |
| `greece.adambrookins.com` | [greece.adambrookins.com](https://github.com/adambrookins/greece.adambrookins.com) |
| `japan.adambrookins.com` | [japan.adambrookins.com](https://github.com/adambrookins/japan.adambrookins.com) |
| `display.adambrookins.com` | Self-hosted SkyHub display (Cloudflare Tunnel) |

### 5. Adding a project card to the landing page

In `index.html`, copy this block inside `.grid`:

```html
<a class="card" href="https://yourproject.adambrookins.com">
  <div class="card-inner">
    <h3>Project Name</h3>
    <p>Short description.</p>
  </div>
  <span class="arrow">→</span>
</a>
```
