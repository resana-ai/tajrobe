{{/* Each component can use an independent OCI digest. Migrations follow the API. */}}
{{- define "tajrobe.workloadImage" -}}
{{- $config := .image -}}
{{- $digest := $config.digest | default "" -}}
{{- if .worker -}}
  {{- $pins := $config.digests | default dict -}}
  {{- $digest = default $digest (get $pins .component) -}}
{{- end -}}
{{- if $digest -}}
  {{- if not (regexMatch "^sha256:[0-9a-f]{64}$" $digest) -}}
    {{- fail "Expected image.digest in the form sha256:<64 lowercase hexadecimal digits>" -}}
  {{- end -}}
  {{- printf "%s@%s" $config.repository $digest -}}
{{- else -}}
  {{- if .requireDigests -}}
    {{- fail (printf "image.requireDigests: missing image digest for %s" .component) -}}
  {{- end -}}
  {{- printf "%s:%s" $config.repository ($config.tag | default .appVersion | toString) -}}
{{- end -}}
{{- end -}}

{{/*
Expand the name of the chart.
*/}}
{{- define "tajrobe.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
*/}}
{{- define "tajrobe.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "tajrobe.labels" -}}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
app.kubernetes.io/name: {{ include "tajrobe.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
resana.ai/product: tajrobe
{{- end }}

{{/*
resana-service library chart helper fallbacks (per Handbook §11)
*/}}
{{- define "resana-service.labels" -}}
{{- include "tajrobe.labels" . }}
{{- end }}

{{- define "resana-service.selectorLabels" -}}
app.kubernetes.io/name: {{ include "tajrobe.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}
