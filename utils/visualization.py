"""Visualization utilities"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from typing import Dict

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("Set2")

def create_compliance_dashboard(breach_df: pd.DataFrame, insights: Dict):
    """Create compliance visualization dashboard"""
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('📊 Compliance & Security Analytics Dashboard', fontsize=16, fontweight='bold')
    
    # Plot 1: Top Breach Methods
    ax1 = axes[0, 0]
    if not breach_df.empty and 'method' in breach_df.columns:
        methods = breach_df['method'].value_counts().head(8)
        colors = sns.color_palette("Reds_r", len(methods))
        bars = ax1.barh(range(len(methods)), methods.values, color=colors)
        ax1.set_yticks(range(len(methods)))
        ax1.set_yticklabels(methods.index, fontsize=9)
        ax1.set_xlabel('Number of Breaches', fontsize=10)
        ax1.set_title('🔴 Top Breach Methods', fontsize=12, fontweight='bold')
        ax1.invert_yaxis()
        
        # Add value labels
        for i, bar in enumerate(bars):
            ax1.text(bar.get_width() + 10, bar.get_y() + bar.get_height()/2, 
                    f'{int(bar.get_width()):,}', va='center', fontsize=8)
    
    # Plot 2: Most Affected Sectors
    ax2 = axes[0, 1]
    if not breach_df.empty and 'sector' in breach_df.columns:
        sectors = breach_df['sector'].value_counts().head(6)
        colors = sns.color_palette("Oranges_r", len(sectors))
        wedges, texts, autotexts = ax2.pie(sectors.values, labels=sectors.index, 
                                            autopct='%1.1f%%', colors=colors)
        ax2.set_title('🏭 Most Affected Industries', fontsize=12, fontweight='bold')
    
    # Plot 3: Breach Trend Over Time
    ax3 = axes[1, 0]
    if not breach_df.empty and 'year' in breach_df.columns:
        yearly = breach_df.groupby('year').size().sort_index()
        ax3.plot(yearly.index, yearly.values, marker='o', linewidth=2, markersize=8, color='darkred')
        ax3.fill_between(yearly.index, yearly.values, alpha=0.3, color='red')
        ax3.set_xlabel('Year', fontsize=10)
        ax3.set_ylabel('Number of Breaches', fontsize=10)
        ax3.set_title('📈 Breach Trend Over Time', fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3)
    
    # Plot 4: Fines by Country (from fines data)
    ax4 = axes[1, 1]
    fines_by_country = insights.get('fine_stats', {}).get('by_country', {})
    if fines_by_country:
        top_countries = dict(list(fines_by_country.items())[:6])
        colors = sns.color_palette("Blues_r", len(top_countries))
        bars = ax4.bar(top_countries.keys(), top_countries.values(), color=colors)
        ax4.set_xlabel('Country', fontsize=10)
        ax4.set_ylabel('Number of Fines', fontsize=10)
        ax4.set_title('💰 GDPR Fines by Country', fontsize=12, fontweight='bold')
        ax4.tick_params(axis='x', rotation=45)
        
        for bar, val in zip(bars, top_countries.values()):
            ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                    str(val), ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    return fig


def create_risk_gauge(risk_score: int, risk_level: str):
    """Create simple risk gauge visualization"""
    
    fig, ax = plt.subplots(figsize=(6, 4))
    
    colors = {'High': 'red', 'Medium': 'orange', 'Low': 'green'}
    color = colors.get(risk_level, 'gray')
    
    # Simple horizontal bar gauge
    ax.barh(['Risk Score'], [risk_score], color=color, height=0.5)
    ax.barh(['Risk Score'], [100], color='lightgray', height=0.5, alpha=0.3)
    ax.set_xlim(0, 100)
    ax.set_xlabel('Risk Score (0-100)', fontsize=10)
    ax.set_title(f'Risk Assessment: {risk_level} Risk ({risk_score}/100)', fontsize=12, fontweight='bold')
    
    # Add threshold lines
    ax.axvline(x=70, color='red', linestyle='--', alpha=0.5, label='High Risk')
    ax.axvline(x=40, color='orange', linestyle='--', alpha=0.5, label='Medium Risk')
    
    ax.legend(loc='lower right')
    
    return fig