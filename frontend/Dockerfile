
# Stage 1: Build the React application
FROM node:24-bookworm-slim AS builder

WORKDIR /app

COPY package.json package-lock.json ./

RUN npm ci

COPY . .

ENV VITE_API_URL=""

RUN npm run build

# Stage 2: Serve the compiled application
FROM nginx:stable-alpine

LABEL org.opencontainers.image.source="https://github.com/traceyomphile/ResViz"
LABEL org.opencontainers.image.description="ResViz React frontend"

COPY nginx.conf /etc/nginx/conf.d/default.conf

COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
