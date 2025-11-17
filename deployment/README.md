# Deployment Guide

## Production Deployment

This guide covers deploying the Portfolio Optimization platform to production.

## Docker Deployment

### Prerequisites

- Docker and Docker Compose installed
- Environment variables configured

### Quick Start

```bash
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
# Edit .env with your settings
```

### Production Configuration

1. **Set Environment**
   ```env
   ENVIRONMENT=production
   ```

2. **Configure CORS**
   ```env
   CORS_ORIGINS=https://yourdomain.com
   ```

3. **Set Security Token**
   ```env
   API_TOKEN=your-secure-token-here
   ```

4. **Configure Rate Limiting**
   ```env
   RATE_LIMIT_PER_MINUTE=60
   ```

## Backend Deployment

### Using Gunicorn

```bash
cd backend
gunicorn main:app -c gunicorn_config.py
```

### Using Docker

```bash
docker build -t portfolio-backend ./backend
docker run -p 8000:8000 --env-file .env portfolio-backend
```

## Frontend Deployment

### Build for Production

```bash
cd frontend
npm run build
npm start
```

### Using Docker

```bash
docker build -t portfolio-frontend ./frontend
docker run -p 3000:3000 -e NEXT_PUBLIC_API_URL=http://your-api-url portfolio-frontend
```

### Static Hosting (Vercel/Netlify)

1. **Vercel**
   ```bash
   npm i -g vercel
   cd frontend
   vercel
   ```

2. **Netlify**
   - Connect repository
   - Build command: `npm run build`
   - Publish directory: `.next`

## Cloud Deployment

### AWS

1. **EC2/ECS**: Use Docker containers
2. **Elastic Beanstalk**: Deploy as application
3. **Lambda**: Serverless deployment (requires adaptation)

### Google Cloud

1. **Cloud Run**: Containerized deployment
2. **App Engine**: Platform-as-a-Service
3. **GKE**: Kubernetes deployment

### Azure

1. **Container Instances**: Docker deployment
2. **App Service**: Platform deployment
3. **AKS**: Kubernetes deployment

## Monitoring

### Health Checks

- Backend: `GET /health`
- Frontend: `GET /api/health`

### Logging

- Logs are written to stdout/stderr
- Use log aggregation service (e.g., CloudWatch, Stackdriver)

### Error Tracking

Configure Sentry (optional):

```env
SENTRY_DSN=your-sentry-dsn
```

## Security Checklist

- [ ] Environment variables secured
- [ ] API authentication enabled
- [ ] Rate limiting configured
- [ ] CORS properly configured
- [ ] Security headers enabled
- [ ] HTTPS enabled
- [ ] Database credentials secured
- [ ] Secrets management in place

## Scaling

### Horizontal Scaling

- Use load balancer
- Multiple backend instances
- Stateless application design

### Vertical Scaling

- Increase worker processes
- Optimize memory usage
- Use caching

## Backup and Recovery

- Database backups (if using database)
- Configuration backups
- Log retention policies

## Troubleshooting

### Common Issues

1. **Port conflicts**: Change ports in docker-compose.yml
2. **Memory issues**: Adjust worker count
3. **Timeout errors**: Increase timeout settings
4. **CORS errors**: Check CORS_ORIGINS configuration

### Debug Mode

```bash
# Enable debug logging
LOG_LEVEL=DEBUG docker-compose up
```

## Support

For deployment issues, see:
- [Developer Guide](../docs/developer_guide.md)
- [Troubleshooting](../docs/user_guide.md#troubleshooting)
