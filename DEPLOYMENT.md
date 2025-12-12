# Deploying to Vercel

This guide will help you deploy the Organization Management Service to Vercel.

## Prerequisites

1. **Vercel Account**: Sign up at [vercel.com](https://vercel.com)
2. **Vercel CLI** (optional but recommended):
   ```bash
   npm install -g vercel
   ```

## Deployment Steps

### Option 1: Deploy via Vercel CLI (Recommended)

1. **Install Vercel CLI** (if not already installed):
   ```bash
   npm install -g vercel
   ```

2. **Login to Vercel**:
   ```bash
   vercel login
   ```

3. **Deploy from project directory**:
   ```bash
   cd c:\Users\rushi\Downloads\Assignment11
   vercel
   ```

4. **Follow the prompts**:
   - Set up and deploy? **Y**
   - Which scope? Select your account
   - Link to existing project? **N** (for first deployment)
   - What's your project's name? `organization-management-service` (or your choice)
   - In which directory is your code located? `./`
   - Want to override the settings? **N**

5. **Set Environment Variables**:
   ```bash
   vercel env add MONGODB_URL
   vercel env add DATABASE_NAME
   vercel env add SECRET_KEY
   ```
   
   When prompted, enter the values from your `.env` file:
   - `MONGODB_URL`: `mongodb+srv://dbuser:Userdb@cluster0.3m1j26p.mongodb.net/?appName=Cluster0`
   - `DATABASE_NAME`: `master_db`
   - `SECRET_KEY`: `change_this_to_a_secure_random_string` (⚠️ **Change this to a secure random string!**)

6. **Deploy to Production**:
   ```bash
   vercel --prod
   ```

### Option 2: Deploy via Vercel Dashboard

1. **Push to GitHub** (if not already):
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

2. **Import Project on Vercel**:
   - Go to [vercel.com/new](https://vercel.com/new)
   - Click "Import Project"
   - Select your GitHub repository
   - Click "Import"

3. **Configure Environment Variables**:
   - In the project settings, go to "Environment Variables"
   - Add the following variables:
     - `MONGODB_URL`: `mongodb+srv://dbuser:Userdb@cluster0.3m1j26p.mongodb.net/?appName=Cluster0`
     - `DATABASE_NAME`: `master_db`
     - `SECRET_KEY`: `<generate-a-secure-random-string>`

4. **Deploy**:
   - Click "Deploy"
   - Wait for the deployment to complete

## Post-Deployment

### Access Your API

Once deployed, your API will be available at:
```
https://your-project-name.vercel.app
```

API Documentation:
```
https://your-project-name.vercel.app/docs
```

### Test the Deployment

Test your endpoints:
```bash
# Test root endpoint
curl https://your-project-name.vercel.app/

# Test API docs
curl https://your-project-name.vercel.app/docs
```

## Important Notes

### ⚠️ Security Considerations

1. **Change the SECRET_KEY**: Generate a secure random string for production:
   ```python
   import secrets
   print(secrets.token_urlsafe(32))
   ```

2. **MongoDB Access**: Ensure your MongoDB Atlas cluster allows connections from Vercel's IP addresses:
   - In MongoDB Atlas, go to Network Access
   - Add IP Address: `0.0.0.0/0` (allows all IPs - use with caution)
   - Or add Vercel's specific IP ranges

3. **Environment Variables**: Never commit `.env` file to version control

### 🔧 Troubleshooting

**Issue: MongoDB Connection Timeout**
- Solution: Check MongoDB Atlas Network Access settings
- Allow access from `0.0.0.0/0` or Vercel's IP ranges

**Issue: Module Not Found**
- Solution: Ensure all dependencies are in `requirements.txt`
- Redeploy after updating requirements

**Issue: Static Files Not Loading**
- Solution: Vercel handles static files differently
- Ensure `static` directory is included in deployment

**Issue: Cold Starts**
- Note: Serverless functions may have cold start delays
- First request after inactivity may be slower

### 📊 Monitoring

- View logs in Vercel Dashboard: Project → Deployments → Select deployment → View logs
- Monitor function execution time and errors

## Updating Your Deployment

To update your deployed application:

```bash
# Make your changes
git add .
git commit -m "Update description"
git push

# Or if using Vercel CLI
vercel --prod
```

## Custom Domain (Optional)

1. Go to your project settings on Vercel
2. Navigate to "Domains"
3. Add your custom domain
4. Follow DNS configuration instructions

## Rollback

If you need to rollback to a previous deployment:
1. Go to Vercel Dashboard → Your Project → Deployments
2. Find the previous working deployment
3. Click "..." → "Promote to Production"

## Support

- Vercel Documentation: https://vercel.com/docs
- FastAPI Documentation: https://fastapi.tiangolo.com/
- MongoDB Atlas: https://www.mongodb.com/docs/atlas/
