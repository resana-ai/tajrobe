# Native jobs export each web image by digest before joining the versioned index.
variable "NATIVE_BY_DIGEST" { default = "false" }

# Multi-architecture Docker Bake definition for Tajrobe Mentorship Marketplace
# Aligned with Engineering Handbook §10.4

variable "TAG" {
  default = "dev"
}

variable "REGISTRY" {
  default = "ghcr.io/resana-ai/tajrobe"
}

group "default" {
  targets = ["api", "web"]
}

target "_python" {
  dockerfile = "deploy/docker/python.Dockerfile"
  platforms  = ["linux/amd64", "linux/arm64"]
  attest     = ["type=provenance,mode=max", "type=sbom"]
}

target "_next" {
  dockerfile = "deploy/docker/next.Dockerfile"
  platforms  = ["linux/amd64", "linux/arm64"]
  attest     = ["type=provenance,mode=max", "type=sbom"]
}

target "api" {
  inherits = ["_python"]
  tags     = ["${REGISTRY}/api:${TAG}"]
}

target "web" {
  inherits = ["_next"]
  args     = { APP = "web" }
  tags     = NATIVE_BY_DIGEST == "true" ? [] : ["${REGISTRY}/web:${TAG}"]
}
