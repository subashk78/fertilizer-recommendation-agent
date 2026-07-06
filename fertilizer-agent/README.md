# 🌱 AgriSmart - AI Fertilizer Recommendation Agent

An intelligent web application that analyzes soil parameters and recommends optimal fertilizer usage for maximum crop yield and sustainable agriculture.

## ✨ Features

- **Smart Soil Analysis** - Input NPK values, pH, rainfall, temperature, and get instant recommendations
- **AI-Powered Recommendations** - Backend algorithm calculates precise fertilizer needs based on 15+ crop types
- **Beautiful Dashboard** - Modern, responsive UI with soil health metrics and application schedules
- **Alternative Options** - Organic and bio-fertilizer alternatives for sustainable farming
- **Best Practices** - Expert tips on timing, water management, and micronutrients
- **Client-Side Fallback** - Works even without backend connection

## 🚀 Quick Deploy to Vercel

### Option 1: Deploy via Vercel CLI
```bash
# Install Vercel CLI
npm i -g vercel

# Navigate to project folder
cd fertilizer-recommendation-agent

# Deploy
vercel --prod
```

### Option 2: Deploy via Vercel Dashboard
1. Go to [vercel.com](https://vercel.com) and sign in
2. Click **"Add New Project"**
3. Import from GitHub or drag & drop the project folder
4. Vercel will auto-detect the configuration from `vercel.json`
5. Click **Deploy**

## 📁 Project Structure

```
fertilizer-recommendation-agent/
├── frontend/
│   └── index.html          # Main UI (single-page application)
├── backend/
│   └── api/
│       └── recommend.py    # Serverless API endpoint
├── vercel.json             # Vercel deployment config
├── requirements.txt        # Python dependencies
├── package.json            # Node.js metadata
└── README.md               # This file
```

## 🔧 API Endpoint

- **GET** `/api/recommend` - Health check
- **POST** `/api/recommend` - Get fertilizer recommendation

### POST Request Body
```json
{
  "crop_type": "rice",
  "soil_type": "loamy",
  "nitrogen": 45.5,
  "phosphorus": 32.0,
  "potassium": 78.2,
  "ph_level": 6.5,
  "rainfall": 1200,
  "temperature": 28.5,
  "field_area": 5.0,
  "growth_stage": "vegetative"
}
```

### Response
```json
{
  "soil_health": { ... },
  "primary": { ... },
  "alternatives": [ ... ],
  "tips": [ ... ]
}
```

## 🌍 Supported Crops

Rice, Wheat, Maize, Cotton, Sugarcane, Tomato, Potato, Onion, Carrot, Soybean, Groundnut, Banana, Grapes, Apple, Coffee

## 🛠️ Tech Stack

- **Frontend**: HTML5, CSS3, Vanilla JavaScript (no frameworks needed!)
- **Backend**: Python (Vercel Serverless Functions)
- **Deployment**: Vercel (Frontend + Backend in one platform)
- **Design**: Modern gradient UI, responsive, mobile-friendly

## 📄 License

MIT License - feel free to use for your projects!
