#!/bin/sh
set -eu

CERTIFICATE="${SSL_CERTIFICATE:-/etc/nginx/ssl/fullchain.pem}"
CERTIFICATE_KEY="${SSL_CERTIFICATE_KEY:-/etc/nginx/ssl/privkey.pem}"

case "${HTTPS_ENABLED:-false}" in
true | 1 | yes | on)
    if [ ! -f "$CERTIFICATE" ] || [ ! -f "$CERTIFICATE_KEY" ]; then
        echo "HTTPS_ENABLED: certificate not found at $CERTIFICATE or key at $CERTIFICATE_KEY" >&2
        exit 1
    fi
    cp /etc/nginx/nginx.https.conf /etc/nginx/conf.d/default.conf
    ;;
*)
    cp /etc/nginx/nginx.http.conf /etc/nginx/conf.d/default.conf
    ;;
esac

exec nginx -g 'daemon off;'