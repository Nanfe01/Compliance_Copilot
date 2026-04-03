"""Load and analyze real datasets"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any
import json
from config import BREACH_DATA_PATH, FINES_DATA_PATH

class DatasetLoader:
    """Loads and processes real compliance datasets"""
    
    def __init__(self):
        self.breach_df = None
        self.fines_df = None
        self.insights = {}
        
    def load_all(self):
        """Load both datasets"""
        print("📊 Loading datasets...")
        
        # Load breach data
        try:
            self.breach_df = pd.read_csv(BREACH_DATA_PATH)
            print(f"   ✅ Loaded {len(self.breach_df):,} breach records")
        except Exception as e:
            print(f"   ❌ Error loading breach data: {e}")
            self.breach_df = pd.DataFrame()
        
        # Load fines data
        try:
            self.fines_df = pd.read_csv(FINES_DATA_PATH)
            print(f"   ✅ Loaded {len(self.fines_df):,} fine records")
        except Exception as e:
            print(f"   ❌ Error loading fines data: {e}")
            self.fines_df = pd.DataFrame()
        
        return self.generate_insights()
    
    def generate_insights(self) -> Dict:
        """Generate insights from both datasets"""
        
        insights = {
            "breach_stats": self._analyze_breaches(),
            "fine_stats": self._analyze_fines(),
            "industry_risk": self._calculate_industry_risk(),
            "top_violations": self._get_top_violations(),
            "trends": self._analyze_trends()
        }
        
        self.insights = insights
        return insights
    
    def _analyze_breaches(self) -> Dict:
        """Analyze breach patterns"""
        if self.breach_df.empty:
            return {}
        
        stats = {
            "total_records": len(self.breach_df),
            "total_records_lost": self.breach_df['records_lost'].sum() if 'records_lost' in self.breach_df.columns else 0,
            "top_sectors": self.breach_df['sector'].value_counts().head(10).to_dict() if 'sector' in self.breach_df.columns else {},
            "top_methods": self.breach_df['method'].value_counts().head(10).to_dict() if 'method' in self.breach_df.columns else {},
            "yearly_breaches": self.breach_df.groupby('year').size().to_dict() if 'year' in self.breach_df.columns else {}
        }
        
        return stats
    
    def _analyze_fines(self) -> Dict:
        """Analyze fine patterns from GDPR/NDPR data"""
        if self.fines_df.empty:
            return {}
        
        # Convert price to numeric
        self.fines_df['price_numeric'] = pd.to_numeric(self.fines_df['price'], errors='coerce')
        
        stats = {
            "total_fines": len(self.fines_df),
            "total_amount": self.fines_df['price_numeric'].sum(),
            "avg_fine": self.fines_df['price_numeric'].mean(),
            "max_fine": self.fines_df['price_numeric'].max(),
            "by_country": self.fines_df['country'].value_counts().head(10).to_dict() if 'country' in self.fines_df.columns else {},
            "by_violation": self.fines_df['type'].value_counts().head(10).to_dict() if 'type' in self.fines_df.columns else {},
            "largest_fines": self.fines_df.nlargest(10, 'price_numeric')[['country', 'price', 'type']].to_dict('records')
        }
        
        return stats
    
    def _calculate_industry_risk(self) -> Dict:
        """Calculate risk levels by industry/sector"""
        industry_risk = {}
        
        if not self.breach_df.empty and 'sector' in self.breach_df.columns:
            sector_counts = self.breach_df['sector'].value_counts()
            
            for sector, count in sector_counts.items():
                risk = "High" if count > 500 else "Medium" if count > 200 else "Low"
                industry_risk[sector] = {
                    "breach_count": count,
                    "risk_level": risk,
                    "percentage": (count / len(self.breach_df)) * 100
                }
        
        return industry_risk
    
    def _get_top_violations(self) -> Dict:
        """Get most common compliance violations"""
        violations = {}
        
        if not self.fines_df.empty and 'type' in self.fines_df.columns:
            violation_counts = self.fines_df['type'].value_counts()
            
            for violation, count in violation_counts.head(10).items():
                violations[violation] = {
                    "count": count,
                    "percentage": (count / len(self.fines_df)) * 100
                }
        
        return violations
    
    def _analyze_trends(self) -> Dict:
        """Analyze trends over time"""
        trends = {}
        
        # Breach trends by year
        if not self.breach_df.empty and 'year' in self.breach_df.columns:
            yearly = self.breach_df.groupby('year').size().sort_index()
            trends['breaches_by_year'] = yearly.to_dict()
            
            if len(yearly) >= 2:
                first = yearly.iloc[0] if len(yearly) > 0 else 0
                last = yearly.iloc[-1] if len(yearly) > 0 else 0
                if first > 0:
                    trends['breach_growth'] = ((last - first) / first) * 100
        
        # Fine trends by year
        if not self.fines_df.empty and 'year' in self.fines_df.columns:
            # Extract year from date if needed
            if 'date' in self.fines_df.columns:
                self.fines_df['year_extracted'] = pd.to_datetime(self.fines_df['date'], errors='coerce').dt.year
                yearly_fines = self.fines_df.groupby('year_extracted')['price_numeric'].sum().sort_index()
                trends['fines_by_year'] = yearly_fines.to_dict()
        
        return trends
    
    def get_relevant_breaches(self, sector: str, method: str = None) -> pd.DataFrame:
        """Get breaches relevant to user's project"""
        if self.breach_df.empty:
            return pd.DataFrame()
        
        filtered = self.breach_df
        if sector and 'sector' in filtered.columns:
            filtered = filtered[filtered['sector'].str.contains(sector, case=False, na=False)]
        
        if method and 'method' in filtered.columns:
            filtered = filtered[filtered['method'].str.contains(method, case=False, na=False)]
        
        return filtered
    
    def get_fines_by_country(self, country: str) -> pd.DataFrame:
        """Get fines for a specific country"""
        if self.fines_df.empty or 'country' not in self.fines_df.columns:
            return pd.DataFrame()
        
        return self.fines_df[self.fines_df['country'].str.contains(country, case=False, na=False)]


# Quick test
if __name__ == "__main__":
    loader = DatasetLoader()
    insights = loader.load_all()
    print("\n📊 Dataset Insights:")
    print(json.dumps(insights, indent=2, default=str)[:1000])