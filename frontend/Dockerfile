# Static web frontend served by an unprivileged NGINX image on port 8080.
# 1.27 was replaced by 1.29 after Trivy reported 3 CRITICAL / 65 HIGH fixable
# CVEs in the older Alpine base; packages are also upgraded at build time.
FROM nginxinc/nginx-unprivileged:1.29-alpine
USER root
# Daily cache-buster so security upgrades are re-applied (see Jenkins build #14).
ARG SECURITY_PATCH_DATE=unset
RUN echo "patch level ${SECURITY_PATCH_DATE}" && apk upgrade --no-cache
USER 101
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY public/ /usr/share/nginx/html/
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=3s CMD wget -q -O /dev/null http://127.0.0.1:8080/healthz || exit 1
