# syntax=docker/dockerfile:1
#
# Cubicle build: the repository root is the build context, the Go module
# lives in backend/. (backend/Dockerfile is the one docker compose uses.)

# ---- build ----
FROM golang:1.27-alpine AS build
WORKDIR /src
COPY backend/go.mod backend/go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download
COPY backend/ ./
RUN --mount=type=cache,target=/go/pkg/mod --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/ ./cmd/...

# ---- run ----
FROM alpine:3.22
RUN apk add --no-cache ca-certificates \
 && addgroup -S -g 10001 app && adduser -S -u 10001 -G app app
COPY --from=build /out/ /app/
COPY --chmod=0755 docker-entrypoint.sh /app/docker-entrypoint.sh
USER app
ENV PORT=8080
EXPOSE 8080
ENTRYPOINT ["/app/docker-entrypoint.sh"]
