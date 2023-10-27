FROM ds_backend:latest as backend

FROM nginx:1.25-alpine

RUN rm -rf /etc/nginx/conf.d
COPY deploy/nginx/host.conf /etc/nginx/conf.d/default.conf
COPY --from=backend /app/static /app/static