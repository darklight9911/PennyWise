# Cubicle build. The repository root is the build context; the Go module
# lives in backend/. (backend/Dockerfile is the one docker compose uses.)
# Cubicle uses the classic builder: no BuildKit-only syntax (RUN --mount, COPY --chmod).

# ---- build ----
FROM golang:1.27-alpine AS build
WORKDIR /src
COPY backend/go.mod backend/go.sum ./
RUN go mod download
COPY backend/ ./
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/ ./cmd/...

# ---- run ----
FROM alpine:3.22
RUN apk add --no-cache ca-certificates \
 && addgroup -S -g 10001 app && adduser -S -u 10001 -G app app
COPY --from=build /out/ /app/
COPY docker-entrypoint.sh /app/docker-entrypoint.sh
RUN chmod 0755 /app/docker-entrypoint.sh
USER app
ENV PORT=8080
EXPOSE 8080
ENTRYPOINT ["/app/docker-entrypoint.sh"]
