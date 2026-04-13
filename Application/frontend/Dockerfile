# Frontend Dockerfile - Multi-stage build
FROM node:20-alpine AS builder

# Build-time API URL: empty = same-origin (proxy); set for Lambda or external API
ARG VITE_API_URL=
ENV VITE_API_URL=$VITE_API_URL

# Set working directory
WORKDIR /app

# Copy package files
COPY package*.json ./
COPY tsconfig.json ./
COPY vite.config.ts ./
COPY drizzle.config.ts ./

# Configure npm for better network reliability
RUN npm config set fetch-timeout 300000 && \
    npm config set fetch-retries 5 && \
    npm config set fetch-retry-mintimeout 20000 && \
    npm config set fetch-retry-maxtimeout 120000

# Install dependencies with retry logic
# Use --legacy-peer-deps to handle peer dependency conflicts with React 19
# Retry up to 3 times if network timeout occurs
RUN for i in 1 2 3; do \
        npm install --legacy-peer-deps && break || \
        (echo "Attempt $i failed, retrying..." && sleep 10); \
    done

# Copy source files (everything is now in frontend folder)
COPY src/ ./src/
COPY server/ ./server/
COPY script/ ./script/
COPY shared/ ./shared/
COPY assets/ ./assets/
COPY index.html ./
COPY error.html ./
COPY public/ ./public/
COPY vite-plugin-*.ts ./
COPY components.json ./
COPY postcss.config.js ./

# Build the application
RUN npm run build

# Verify build output
RUN ls -la /app/dist && \
    ls -la /app/dist/public || echo "Warning: dist/public not found" && \
    echo "Build verification complete"

# Production stage
FROM node:20-alpine

WORKDIR /app

# Copy built files and necessary files
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/package*.json ./
COPY --from=builder /app/node_modules ./node_modules

# Verify files are copied correctly
RUN ls -la /app/dist && \
    ls -la /app/dist/public || echo "Warning: dist/public not found in production stage"

# Expose port
EXPOSE 5000

# Set environment variables
ENV NODE_ENV=production
ENV PORT=5000

# Run the production server
CMD ["node", "dist/index.cjs"]


