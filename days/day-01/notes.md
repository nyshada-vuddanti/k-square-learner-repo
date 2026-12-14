# Day 1 – ClaimDesk Docker Image Optimization

## 1. Measure the original Docker image

Build the starter image and check its size.

```bash
docker build -t claimdesk:before .
docker images
```

**Initial image size:**
- Disk usage: 1.75 GB
- Content size: 456 MB

**Learning:** Measure the original image before optimization so improvements can be compared.

## 2. Optimize the Dockerfile

Updated the Dockerfile with:
- A lightweight base image: `python:3.12-slim`.
- A multi-stage build to separate dependency installation from the runtime image.
- Only the required application files and scripts in the final image.
- A non-root user (`appuser`).
- Port declaration using `EXPOSE 8000`.
- A `HEALTHCHECK` for the `/health` endpoint.

Created a `.dockerignore` file to exclude unnecessary files from the build context:
`.git`, `tests/`, `k8s/`, `__pycache__/`, and `*.pyc`.

**Learning:** Multi-stage builds, lightweight base images, and `.dockerignore` help reduce image size. Running as a non-root user improves container security.

## 3. Build and verify the optimized image

```bash
docker build -t claimdesk:day1 .
docker images
```

**Optimized image size:**
- Disk usage: 252 MB
- Content size: 60.6 MB

Disk usage decreased from **1.75 GB to 252 MB** (approximately **85.6% smaller**).

Verify that the container runs as a non-root user:

```bash
docker run --rm claimdesk:day1 whoami
```

Expected output:

```text
appuser
```

**Learning:** The `whoami` check confirms which user runs inside the container.

## 4. Push the image to Docker Hub

Created a `claimdesk` repository on Docker Hub.

Log in:

```bash
docker login
```

Tag the local image with the Docker Hub repository name:

```bash
docker tag claimdesk:day1 nyshadav/claimdesk:day1
```

Push the image:

```bash
docker push nyshadav/claimdesk:day1
```

Optionally, verify that the image can be pulled:

```bash
docker pull nyshadav/claimdesk:day1
```

**Published image:** `nyshadav/claimdesk:day1`

**Learning:**
- `docker tag` gives the local image its registry/repository name.
- `docker push` uploads the image to Docker Hub.
- `docker pull` downloads an image from a registry.

## 5. Key concepts learned

1. Docker images and containers.
2. Lightweight base images.
3. Multi-stage Docker builds.
4. Docker build context and `.dockerignore`.
5. Running containers as non-root users.
6. `EXPOSE` and `HEALTHCHECK`.
7. Docker image tagging, pushing, and pulling.

## Final outcome

Optimized the ClaimDesk Docker image, reducing its reported disk usage from **1.75 GB to 252 MB**; verified non-root execution; configured a health check; and published the optimized image to Docker Hub.
