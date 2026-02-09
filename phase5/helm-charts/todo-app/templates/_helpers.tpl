{{/*
Expand the name of the chart.
*/}}
{{- define "todo-cloud.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
*/}}
{{- define "todo-cloud.fullname" -}}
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
Create chart name and version as used by the chart label.
*/}}
{{- define "todo-cloud.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "todo-cloud.labels" -}}
helm.sh/chart: {{ include "todo-cloud.chart" . }}
{{ include "todo-cloud.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "todo-cloud.selectorLabels" -}}
app.kubernetes.io/name: {{ include "todo-cloud.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{/*
Create the name of the service account to use
*/}}
{{- define "todo-cloud.serviceAccountName" -}}
{{- if .Values.serviceAccount.create }}
{{- default (include "todo-cloud.fullname" .) .Values.serviceAccount.name }}
{{- else }}
{{- default "default" .Values.serviceAccount.name }}
{{- end }}
{{- end }}

{{/*
Backend specific labels
*/}}
{{- define "todo-cloud.backend.labels" -}}
{{ include "todo-cloud.labels" . }}
app.kubernetes.io/component: backend
{{- end }}

{{/*
Backend selector labels
*/}}
{{- define "todo-cloud.backend.selectorLabels" -}}
{{ include "todo-cloud.selectorLabels" . }}
app.kubernetes.io/component: backend
{{- end }}

{{/*
Frontend specific labels
*/}}
{{- define "todo-cloud.frontend.labels" -}}
{{ include "todo-cloud.labels" . }}
app.kubernetes.io/component: frontend
{{- end }}

{{/*
Frontend selector labels
*/}}
{{- define "todo-cloud.frontend.selectorLabels" -}}
{{ include "todo-cloud.selectorLabels" . }}
app.kubernetes.io/component: frontend
{{- end }}

{{/*
Database URL
*/}}
{{- define "todo-cloud.databaseUrl" -}}
{{- if .Values.postgresql.enabled }}
{{- printf "postgresql+asyncpg://%s:%s@%s-postgresql:5432/%s" .Values.postgresql.auth.username .Values.postgresql.auth.password (include "todo-cloud.fullname" .) .Values.postgresql.auth.database }}
{{- else if .Values.externalDatabase.enabled }}
{{- printf "postgresql+asyncpg://%s:$(DATABASE_PASSWORD)@%s:%d/%s" .Values.externalDatabase.user .Values.externalDatabase.host (int .Values.externalDatabase.port) .Values.externalDatabase.database }}
{{- end }}
{{- end }}

{{/*
Redis URL
*/}}
{{- define "todo-cloud.redisUrl" -}}
{{- if .Values.redis.enabled }}
{{- printf "redis://:%s@%s-redis-master:6379/0" .Values.redis.auth.password (include "todo-cloud.fullname" .) }}
{{- else if .Values.externalRedis.enabled }}
{{- printf "redis://:%s@%s:%d/0" "$(REDIS_PASSWORD)" .Values.externalRedis.host (int .Values.externalRedis.port) }}
{{- end }}
{{- end }}
