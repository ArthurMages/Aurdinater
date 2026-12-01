---
title: "Certificat TLS expiré en production : que faire ?"
type: fiche
author: ArthurMages
date: 2026-12-01
category: securite
tags: [tls, certificats, incident]
summary: "Diagnostiquer et renouveler un certificat TLS expiré, puis éviter que cela se reproduise."
---

## Symptôme

Les navigateurs affichent `NET::ERR_CERT_DATE_INVALID`, les appels d'API échouent avec `certificate has expired`.

## Diagnostic

```bash
# 1. Dates de validité du certificat servi
echo | openssl s_client -connect site.example.org:443 -servername site.example.org 2>/dev/null \
  | openssl x509 -noout -dates -issuer

# 2. Le renouvellement automatique a-t-il échoué ?
sudo certbot certificates
sudo journalctl -u certbot.timer --since "-7 days"
```

## Résolution

1. Renouveler : `sudo certbot renew --cert-name site.example.org`.
2. Recharger le serveur web pour qu'il serve le nouveau certificat : `sudo systemctl reload nginx`.
3. Vérifier à nouveau avec la commande `openssl` ci-dessus.
4. Si le certificat est géré par un répartiteur de charge ou un CDN, le renouveler à cet endroit : le serveur d'origine n'est pas en cause.

## Prévention

- Superviser l'expiration avec le `blackbox_exporter` de Prometheus (`probe_ssl_earliest_cert_expiry`) et alerter 14 jours avant.
- Tester le renouvellement : `sudo certbot renew --dry-run`.
- Documenter l'emplacement de chaque certificat ([guide Let's Encrypt](https://letsencrypt.org/docs/)).
