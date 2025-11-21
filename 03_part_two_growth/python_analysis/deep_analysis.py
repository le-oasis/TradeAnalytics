"""
VALR Growth Team - Insights Analysis
Part 2: Patterns, Opportunities, and Risks

This script generates 6 key visualizations for growth team decision-making.
Based on analysis from: 05_general_notebook/valr_data_analysis.ipynb
"""

import pandas as pd
import numpy as np
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Styling
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (16, 10)
plt.rcParams['font.size'] = 10

# Database connection (relative path)
ROOT = Path(__file__).parent.parent.parent
DB_PATH = ROOT / "04_database_store" / "valr_analysis.db"

# Output directory for visualizations
OUTPUT_DIR = Path(__file__).parent.parent / "visualizations"
OUTPUT_DIR.mkdir(exist_ok=True)

print(f"\nConnecting to database: {DB_PATH}")
print(f"Output directory: {OUTPUT_DIR}")
conn = sqlite3.connect(DB_PATH)

# Load data
print("Loading data...")
users = pd.read_sql("SELECT * FROM users", conn)
trades = pd.read_sql("SELECT * FROM trades", conn)
trades['timestamp'] = pd.to_datetime(trades['timestamp'])
trades['trade_value'] = trades['quantity'] * trades['price']
trades['date'] = trades['timestamp'].dt.date
trades['hour'] = trades['timestamp'].dt.hour
trades['day_name'] = trades['timestamp'].dt.day_name()

# Merge with users
trades_full = trades.merge(users[['user_id', 'tier', 'created_at']], on='user_id', how='left')
trades_full['created_at'] = pd.to_datetime(trades_full['created_at'])

print("\n" + "="*80)
print("GROWTH TEAM INSIGHTS - GENERATING VISUALIZATIONS")
print("="*80)

# ============================================================================
# INSIGHT 1: USER ENGAGEMENT LEVELS
# ============================================================================
print("\n1. Analyzing user engagement levels...")

fig, axes = plt.subplots(2, 2, figsize=(18, 12))
fig.suptitle('Insight 1: User Engagement Levels', fontsize=16, fontweight='bold', y=0.995)

# 1.1: User segmentation by total trades
user_trades = trades_full.groupby('user_id').size()

def segment_users(count):
    if count <= 1:
        return '1 trade (one-time)'
    elif count <= 5:
        return '2-5 trades (low activity)'
    elif count <= 20:
        return '6-20 trades (moderate)'
    elif count <= 50:
        return '21-50 trades (active)'
    else:
        return '50+ trades (power user)'

user_segments = user_trades.apply(segment_users).value_counts()
segment_order = ['1 trade (one-time)', '2-5 trades (low activity)',
                 '6-20 trades (moderate)', '21-50 trades (active)',
                 '50+ trades (power user)']
user_segments = user_segments.reindex([s for s in segment_order if s in user_segments.index])

ax = axes[0, 0]
user_segments.plot(kind='barh', ax=ax, color='steelblue', edgecolor='black')
ax.set_title('User Segmentation by Trading Activity', fontsize=12, fontweight='bold')
ax.set_xlabel('Number of Users')
ax.set_ylabel('Activity Segment')
ax.grid(alpha=0.3, axis='x')

for i, v in enumerate(user_segments.values):
    ax.text(v + 2, i, str(v), va='center', fontweight='bold')

# 1.2: Tier distribution
tier_counts = users['tier'].value_counts()

ax = axes[0, 1]
colors = {'Retail': '#95a5a6', 'Advanced': '#3498db', 'VIP': '#e74c3c', 'Institutional': '#f39c12'}
tier_colors = [colors.get(t, 'gray') for t in tier_counts.index]
tier_counts.plot(kind='pie', ax=ax, autopct='%1.1f%%', colors=tier_colors, startangle=90)
ax.set_title('User Distribution by Tier', fontsize=12, fontweight='bold')
ax.set_ylabel('')

# 1.3: Engagement by tier (avg trades)
tier_engagement = trades_full.groupby(['user_id', 'tier']).size().reset_index()
tier_engagement.columns = ['user_id', 'tier', 'trades']
tier_avg = tier_engagement.groupby('tier')['trades'].mean().sort_values()

ax = axes[1, 0]
tier_avg.plot(kind='barh', ax=ax, color='green', edgecolor='black')
ax.set_title('Average Trades per User by Tier', fontsize=12, fontweight='bold')
ax.set_xlabel('Avg Number of Trades')
ax.set_ylabel('User Tier')
ax.grid(alpha=0.3, axis='x')

for i, v in enumerate(tier_avg.values):
    ax.text(v + 0.5, i, f'{v:.1f}', va='center', fontweight='bold')

# 1.4: Active users over time
daily_active_users = trades_full.groupby('date')['user_id'].nunique()

ax = axes[1, 1]
daily_active_users.plot(ax=ax, marker='o', linewidth=2, color='purple')
ax.axhline(daily_active_users.mean(), color='red', linestyle='--',
           label=f'Avg: {daily_active_users.mean():.0f} users/day')
ax.set_title('Daily Active Users Trend', fontsize=12, fontweight='bold')
ax.set_xlabel('Date')
ax.set_ylabel('Active Users')
ax.legend()
ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'insight1_user_lifecycle.png', dpi=300, bbox_inches='tight')
print("   ✓ Created: insight1_user_lifecycle.png")
plt.close()

# ============================================================================
# INSIGHT 2: TRADING TIME PATTERNS
# ============================================================================
print("\n2. Analyzing trading time patterns...")

fig, axes = plt.subplots(2, 2, figsize=(18, 12))
fig.suptitle('Insight 2: Trading Time Patterns', fontsize=16, fontweight='bold', y=0.995)

# 2.1: Hourly trading activity
hourly_trades = trades_full.groupby('hour').size()

ax = axes[0, 0]
hourly_trades.plot(kind='bar', ax=ax, color='steelblue', edgecolor='black')
ax.set_title('Trading Activity by Hour of Day', fontsize=12, fontweight='bold')
ax.set_xlabel('Hour (24h format)')
ax.set_ylabel('Number of Trades')
ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
ax.grid(alpha=0.3, axis='y')

peak_hour = hourly_trades.idxmax()
ax.axvline(peak_hour, color='red', linestyle='--', linewidth=2,
           label=f'Peak: {peak_hour}:00 ({hourly_trades[peak_hour]} trades)')
ax.legend()

# 2.2: Day of week patterns
dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
dow_trades = trades_full['day_name'].value_counts().reindex(dow_order)

ax = axes[0, 1]
dow_trades.plot(kind='bar', ax=ax, color='coral', edgecolor='black')
ax.set_title('Trading Activity by Day of Week', fontsize=12, fontweight='bold')
ax.set_xlabel('Day')
ax.set_ylabel('Number of Trades')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
ax.grid(alpha=0.3, axis='y')
ax.axhline(dow_trades.mean(), color='red', linestyle='--', label=f'Avg: {dow_trades.mean():.0f}')
ax.legend()

# 2.3: Daily volume trend
daily_volume = trades_full.groupby('date')['trade_value'].sum()

ax = axes[1, 0]
daily_volume.div(1e6).plot(ax=ax, marker='o', linewidth=2, color='green')
ax.set_title('Daily Trading Volume', fontsize=12, fontweight='bold')
ax.set_xlabel('Date')
ax.set_ylabel('Volume (ZAR Millions)')
ax.grid(alpha=0.3)
ax.axhline(daily_volume.mean() / 1e6, color='red', linestyle='--',
           label=f'Avg: {daily_volume.mean()/1e6:.2f}M')
ax.legend()

# 2.4: Peak windows analysis
peak_window_trades = trades_full[
    ((trades_full['hour'] >= 8) & (trades_full['hour'] <= 12)) |
    ((trades_full['hour'] >= 17) & (trades_full['hour'] <= 20))
]
peak_pct = len(peak_window_trades) / len(trades_full) * 100

ax = axes[1, 1]
window_data = pd.DataFrame({
    'Window': ['Peak Windows\n(8am-12pm, 5pm-8pm)', 'Off-Peak Hours'],
    'Trades': [len(peak_window_trades), len(trades_full) - len(peak_window_trades)]
})
window_data.plot(x='Window', y='Trades', kind='bar', ax=ax,
                 color=['#e74c3c', '#95a5a6'], edgecolor='black', legend=False)
ax.set_title(f'Peak vs Off-Peak Trading ({peak_pct:.1f}% in peak windows)',
             fontsize=12, fontweight='bold')
ax.set_ylabel('Number of Trades')
ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
ax.grid(alpha=0.3, axis='y')

for i, v in enumerate(window_data['Trades'].values):
    ax.text(i, v + 100, f'{v:,}\n({v/len(trades_full)*100:.1f}%)', ha='center', fontweight='bold')

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'insight2_temporal_anomalies.png', dpi=300, bbox_inches='tight')
print("   ✓ Created: insight2_temporal_anomalies.png")
plt.close()

# ============================================================================
# INSIGHT 3: CROSS-PAIR ENGAGEMENT
# ============================================================================
print("\n3. Analyzing cross-pair engagement...")

fig, axes = plt.subplots(2, 2, figsize=(18, 12))
fig.suptitle('Insight 3: Cross-Pair Engagement', fontsize=16, fontweight='bold', y=0.995)

# 3.1: Number of pairs traded per user
pairs_per_user = trades_full.groupby('user_id')['pair_id'].nunique()

ax = axes[0, 0]
pairs_per_user.value_counts().sort_index().plot(kind='bar', ax=ax,
                                                 color='orange', edgecolor='black')
ax.set_title(f'Users by Number of Pairs Traded (Avg: {pairs_per_user.mean():.1f} pairs)',
             fontsize=12, fontweight='bold')
ax.set_xlabel('Number of Pairs Traded')
ax.set_ylabel('Number of Users')
ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
ax.grid(alpha=0.3, axis='y')

# 3.2: Multi-pair vs single-pair
multi_pair_pct = (pairs_per_user > 1).sum() / len(pairs_per_user) * 100

ax = axes[0, 1]
pair_data = pd.DataFrame({
    'Category': ['Multi-Pair\nTraders', 'Single-Pair\nTraders'],
    'Users': [(pairs_per_user > 1).sum(), (pairs_per_user == 1).sum()]
})
colors_pie = ['#2ecc71', '#e74c3c']
ax.pie(pair_data['Users'], labels=pair_data['Category'], autopct='%1.1f%%',
       colors=colors_pie, startangle=90)
ax.set_title(f'{multi_pair_pct:.1f}% of Users Trade Multiple Pairs',
             fontsize=12, fontweight='bold')

# 3.3: Trades per pair
trades_per_pair = trades_full['pair_id'].value_counts().sort_values(ascending=True)

ax = axes[1, 0]
trades_per_pair.plot(kind='barh', ax=ax, color='teal', edgecolor='black')
ax.set_title('Trading Activity by Pair', fontsize=12, fontweight='bold')
ax.set_xlabel('Number of Trades')
ax.set_ylabel('Trading Pair')
ax.grid(alpha=0.3, axis='x')

for i, v in enumerate(trades_per_pair.values):
    ax.text(v + 20, i, str(v), va='center', fontweight='bold')

# 3.4: Volume by pair
volume_per_pair = trades_full.groupby('pair_id')['trade_value'].sum().sort_values(ascending=True)

ax = axes[1, 1]
volume_per_pair.div(1e6).plot(kind='barh', ax=ax, color='green', edgecolor='black')
ax.set_title('Trading Volume by Pair', fontsize=12, fontweight='bold')
ax.set_xlabel('Total Volume (ZAR Millions)')
ax.set_ylabel('Trading Pair')
ax.grid(alpha=0.3, axis='x')

for i, v in enumerate(volume_per_pair.values):
    ax.text(v/1e6 + 1, i, f'{v/1e6:.1f}M', va='center', fontweight='bold')

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'insight4_cross_sell.png', dpi=300, bbox_inches='tight')
print("   ✓ Created: insight4_cross_sell.png")
plt.close()

# ============================================================================
# INSIGHT 4: USER ACTIVATION TIMELINE
# ============================================================================
print("\n4. Analyzing user activation timeline...")

fig, axes = plt.subplots(2, 2, figsize=(18, 12))
fig.suptitle('Insight 4: User Activation Timeline', fontsize=16, fontweight='bold', y=0.995)

# Calculate days to first trade
first_trades = trades_full.sort_values('timestamp').groupby('user_id').first()
first_trades['days_to_first_trade'] = (first_trades['timestamp'] - first_trades['created_at']).dt.days

# 4.1: Distribution of days to first trade
ax = axes[0, 0]
first_trades['days_to_first_trade'].hist(bins=50, ax=ax, color='purple', edgecolor='black')
ax.set_title(f'Days to First Trade (Median: {first_trades["days_to_first_trade"].median():.0f} days)',
             fontsize=12, fontweight='bold')
ax.set_xlabel('Days from Registration to First Trade')
ax.set_ylabel('Number of Users')
ax.axvline(first_trades['days_to_first_trade'].median(), color='red', linestyle='--',
           linewidth=2, label=f'Median: {first_trades["days_to_first_trade"].median():.0f} days')
ax.legend()
ax.grid(alpha=0.3)

# 4.2: Activation segments
def activation_segment(days):
    if days == 0:
        return 'Same day'
    elif days <= 7:
        return '1-7 days'
    elif days <= 30:
        return '8-30 days'
    else:
        return '30+ days'

activation_segments = first_trades['days_to_first_trade'].apply(activation_segment).value_counts()
segment_order = ['Same day', '1-7 days', '8-30 days', '30+ days']
activation_segments = activation_segments.reindex([s for s in segment_order if s in activation_segments.index])

ax = axes[0, 1]
activation_segments.plot(kind='bar', ax=ax, color='coral', edgecolor='black')
ax.set_title('User Activation Timeline Distribution', fontsize=12, fontweight='bold')
ax.set_xlabel('Time to First Trade')
ax.set_ylabel('Number of Users')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
ax.grid(alpha=0.3, axis='y')

for i, v in enumerate(activation_segments.values):
    pct = v / activation_segments.sum() * 100
    ax.text(i, v + 5, f'{v}\n({pct:.1f}%)', ha='center', fontweight='bold')

# 4.3: First pair traded (entry points)
first_pairs = first_trades['pair_id'].value_counts()

ax = axes[1, 0]
first_pairs.plot(kind='barh', ax=ax, color='steelblue', edgecolor='black')
ax.set_title('First Pair Traded by New Users (Entry Points)', fontsize=12, fontweight='bold')
ax.set_xlabel('Number of Users')
ax.set_ylabel('Trading Pair')
ax.grid(alpha=0.3, axis='x')

for i, v in enumerate(first_pairs.values):
    pct = v / first_pairs.sum() * 100
    ax.text(v + 2, i, f'{v} ({pct:.1f}%)', va='center', fontweight='bold')

# 4.4: Early activity correlation (first week)
trades_full['days_since_reg'] = (trades_full['timestamp'] - trades_full['created_at']).dt.days
first_week = trades_full[trades_full['days_since_reg'] <= 7]
first_week_activity = first_week.groupby('user_id').size()
total_activity = trades_full.groupby('user_id').size()

correlation_data = pd.DataFrame({
    'first_week_trades': first_week_activity,
    'total_trades': total_activity
}).fillna(0)

ax = axes[1, 1]
ax.scatter(correlation_data['first_week_trades'], correlation_data['total_trades'],
           alpha=0.5, s=50, color='green', edgecolor='black')
ax.set_title('First Week Activity vs Total Trades', fontsize=12, fontweight='bold')
ax.set_xlabel('Trades in First Week')
ax.set_ylabel('Total Trades')
ax.grid(alpha=0.3)

corr = correlation_data['first_week_trades'].corr(correlation_data['total_trades'])
ax.text(0.05, 0.95, f'Correlation: {corr:.3f}', transform=ax.transAxes,
        bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7),
        fontsize=11, verticalalignment='top')

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'insight1_user_lifecycle.png', dpi=300, bbox_inches='tight')
print("   ✓ Updated: insight1_user_lifecycle.png (activation analysis)")
plt.close()

# ============================================================================
# INSIGHT 5: BUY/SELL BALANCE BY PAIR
# ============================================================================
print("\n5. Analyzing buy/sell balance...")

fig, axes = plt.subplots(2, 2, figsize=(18, 12))
fig.suptitle('Insight 5: Buy/Sell Balance by Pair', fontsize=16, fontweight='bold', y=0.995)

# 5.1: Buy vs Sell distribution overall
side_counts = trades_full['side'].value_counts()

ax = axes[0, 0]
side_counts.plot(kind='pie', ax=ax, autopct='%1.1f%%', colors=['#2ecc71', '#e74c3c'],
                 startangle=90)
ax.set_title(f'Overall Buy/Sell Distribution (Ratio: {side_counts["buy"]/side_counts["sell"]:.2f})',
             fontsize=12, fontweight='bold')
ax.set_ylabel('')

# 5.2: Buy percentage by pair
buy_sell_by_pair = trades_full.groupby(['pair_id', 'side']).size().unstack(fill_value=0)
buy_sell_by_pair['buy_pct'] = buy_sell_by_pair['buy'] / (buy_sell_by_pair['buy'] + buy_sell_by_pair['sell']) * 100
buy_sell_by_pair = buy_sell_by_pair.sort_values('buy_pct')

ax = axes[0, 1]
buy_sell_by_pair['buy_pct'].plot(kind='barh', ax=ax, color='teal', edgecolor='black')
ax.axvline(50, color='red', linestyle='--', linewidth=2, label='50% (Perfect Balance)')
ax.set_title('Buy Percentage by Trading Pair', fontsize=12, fontweight='bold')
ax.set_xlabel('Buy %')
ax.set_ylabel('Trading Pair')
ax.set_xlim(0, 100)
ax.legend()
ax.grid(alpha=0.3, axis='x')

for i, v in enumerate(buy_sell_by_pair['buy_pct'].values):
    ax.text(v + 1, i, f'{v:.1f}%', va='center', fontweight='bold')

# 5.3: Buy vs Sell volume by pair
buy_volume = trades_full[trades_full['side'] == 'buy'].groupby('pair_id')['trade_value'].sum()
sell_volume = trades_full[trades_full['side'] == 'sell'].groupby('pair_id')['trade_value'].sum()

ax = axes[1, 0]
x = np.arange(len(buy_volume))
width = 0.35
ax.bar(x - width/2, buy_volume.div(1e6), width, label='Buy Volume', color='#2ecc71', edgecolor='black')
ax.bar(x + width/2, sell_volume.div(1e6), width, label='Sell Volume', color='#e74c3c', edgecolor='black')
ax.set_title('Buy vs Sell Volume by Pair', fontsize=12, fontweight='bold')
ax.set_xlabel('Trading Pair')
ax.set_ylabel('Volume (ZAR Millions)')
ax.set_xticks(x)
ax.set_xticklabels(buy_volume.index, rotation=45, ha='right')
ax.legend()
ax.grid(alpha=0.3, axis='y')

# 5.4: Trade count by side and pair
ax = axes[1, 1]
buy_sell_by_pair[['buy', 'sell']].plot(kind='barh', ax=ax, color=['#2ecc71', '#e74c3c'],
                                        edgecolor='black', stacked=False)
ax.set_title('Trade Count: Buy vs Sell by Pair', fontsize=12, fontweight='bold')
ax.set_xlabel('Number of Trades')
ax.set_ylabel('Trading Pair')
ax.legend(title='Side')
ax.grid(alpha=0.3, axis='x')

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'insight6_predictive_indicators.png', dpi=300, bbox_inches='tight')
print("   ✓ Created: insight6_predictive_indicators.png (buy/sell analysis)")
plt.close()

# ============================================================================
# INSIGHT 6: TIER PERFORMANCE
# ============================================================================
print("\n6. Analyzing tier performance...")

fig, axes = plt.subplots(2, 2, figsize=(18, 12))
fig.suptitle('Insight 6: Tier Performance', fontsize=16, fontweight='bold', y=0.995)

# 6.1: Users by tier
tier_users = users['tier'].value_counts()

ax = axes[0, 0]
tier_users.plot(kind='bar', ax=ax, color=['#95a5a6', '#3498db', '#e74c3c', '#f39c12'],
                edgecolor='black')
ax.set_title('Number of Users by Tier', fontsize=12, fontweight='bold')
ax.set_xlabel('Tier')
ax.set_ylabel('Number of Users')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
ax.grid(alpha=0.3, axis='y')

for i, v in enumerate(tier_users.values):
    pct = v / tier_users.sum() * 100
    ax.text(i, v + 5, f'{v}\n({pct:.1f}%)', ha='center', fontweight='bold')

# 6.2: Revenue by tier
tier_revenue = trades_full.groupby('tier')['fee_paid'].sum().sort_values(ascending=False)

ax = axes[0, 1]
tier_revenue.plot(kind='bar', ax=ax, color=['#95a5a6', '#3498db', '#e74c3c', '#f39c12'],
                  edgecolor='black')
ax.set_title('Total Revenue by Tier', fontsize=12, fontweight='bold')
ax.set_xlabel('Tier')
ax.set_ylabel('Revenue (ZAR)')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
ax.grid(alpha=0.3, axis='y')

for i, v in enumerate(tier_revenue.values):
    pct = v / tier_revenue.sum() * 100
    ax.text(i, v + 500, f'R{v:,.0f}\n({pct:.1f}%)', ha='center', fontweight='bold', fontsize=9)

# 6.3: Revenue per user by tier
tier_users_count = trades_full.groupby('tier')['user_id'].nunique()
tier_revenue_per_user = tier_revenue / tier_users_count

ax = axes[1, 0]
tier_revenue_per_user.sort_values().plot(kind='barh', ax=ax,
                                         color=['#95a5a6', '#3498db', '#e74c3c', '#f39c12'],
                                         edgecolor='black')
ax.set_title('Average Revenue per User by Tier', fontsize=12, fontweight='bold')
ax.set_xlabel('Avg Revenue per User (ZAR)')
ax.set_ylabel('Tier')
ax.grid(alpha=0.3, axis='x')

for i, v in enumerate(tier_revenue_per_user.sort_values().values):
    ax.text(v + 50, i, f'R{v:,.0f}', va='center', fontweight='bold')

# 6.4: Users vs Revenue % by tier
tier_user_pct = (tier_users_count / tier_users_count.sum() * 100).sort_index()
tier_rev_pct = (tier_revenue / tier_revenue.sum() * 100).sort_index()

ax = axes[1, 1]
x = np.arange(len(tier_user_pct))
width = 0.35
ax.bar(x - width/2, tier_user_pct, width, label='% of Users', color='#3498db', edgecolor='black')
ax.bar(x + width/2, tier_rev_pct, width, label='% of Revenue', color='#e74c3c', edgecolor='black')
ax.set_title('Tier Efficiency: User % vs Revenue %', fontsize=12, fontweight='bold')
ax.set_ylabel('Percentage')
ax.set_xticks(x)
ax.set_xticklabels(tier_user_pct.index, rotation=45, ha='right')
ax.legend()
ax.grid(alpha=0.3, axis='y')

for i in range(len(tier_user_pct)):
    ax.text(i - width/2, tier_user_pct.iloc[i] + 1, f'{tier_user_pct.iloc[i]:.1f}%',
            ha='center', fontsize=9, fontweight='bold')
    ax.text(i + width/2, tier_rev_pct.iloc[i] + 1, f'{tier_rev_pct.iloc[i]:.1f}%',
            ha='center', fontsize=9, fontweight='bold')

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'insight3_tier_opportunities.png', dpi=300, bbox_inches='tight')
print("   ✓ Created: insight3_tier_opportunities.png")
plt.close()

# ============================================================================
# BONUS: REVENUE CONCENTRATION (RISK ANALYSIS)
# ============================================================================
print("\nBonus: Creating revenue concentration visualization...")

fig, axes = plt.subplots(2, 2, figsize=(18, 12))
fig.suptitle('Revenue Concentration & Risk Analysis', fontsize=16, fontweight='bold', y=0.995)

# Lorenz curve
user_revenue = trades_full.groupby('user_id')['fee_paid'].sum().sort_values()
cumsum_revenue = user_revenue.cumsum()
cumsum_users = np.arange(1, len(user_revenue) + 1)

ax = axes[0, 0]
ax.plot(cumsum_users / len(user_revenue) * 100,
        cumsum_revenue / cumsum_revenue.iloc[-1] * 100,
        linewidth=3, color='#e74c3c', label='Actual Distribution')
ax.plot([0, 100], [0, 100], linestyle='--', color='gray', linewidth=2, label='Perfect Equality')
ax.fill_between(cumsum_users / len(user_revenue) * 100,
                cumsum_revenue / cumsum_revenue.iloc[-1] * 100,
                alpha=0.3, color='#e74c3c')
ax.set_title('Revenue Concentration (Lorenz Curve)', fontsize=12, fontweight='bold')
ax.set_xlabel('Cumulative % of Users')
ax.set_ylabel('Cumulative % of Revenue')
ax.legend()
ax.grid(alpha=0.3)

# Calculate Gini coefficient
gini = 1 - 2 * np.trapz(cumsum_revenue / cumsum_revenue.iloc[-1],
                         cumsum_users / len(user_revenue))
ax.text(50, 20, f'Gini Coefficient: {gini:.3f}',
        bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7),
        fontsize=11, ha='center')

# Top users
top_users = user_revenue.nlargest(20)
ax = axes[0, 1]
top_users.plot(kind='barh', ax=ax, color='#e74c3c', edgecolor='black')
ax.set_title(f'Top 20 Users by Revenue ({top_users.sum()/user_revenue.sum()*100:.1f}% of total)',
             fontsize=12, fontweight='bold')
ax.set_xlabel('Revenue (ZAR)')
ax.set_ylabel('User Rank')
ax.grid(alpha=0.3, axis='x')

# Decile analysis
user_revenue_sorted = user_revenue.sort_values(ascending=False).reset_index(drop=True)
deciles = []
for i in range(10):
    start = int(len(user_revenue_sorted) * i / 10)
    end = int(len(user_revenue_sorted) * (i+1) / 10)
    decile_revenue = user_revenue_sorted.iloc[start:end].sum()
    deciles.append(decile_revenue)

ax = axes[1, 0]
decile_labels = [f'D{i+1}\n(Top {(i+1)*10}%)' for i in range(10)]
ax.bar(range(10), deciles, color='#3498db', edgecolor='black')
ax.set_title('Revenue by User Decile', fontsize=12, fontweight='bold')
ax.set_xlabel('Decile')
ax.set_ylabel('Revenue (ZAR)')
ax.set_xticks(range(10))
ax.set_xticklabels(decile_labels, fontsize=8)
ax.grid(alpha=0.3, axis='y')

# Daily revenue volatility
daily_revenue = trades_full.groupby('date')['fee_paid'].sum()

ax = axes[1, 1]
daily_revenue.plot(ax=ax, marker='o', linewidth=2, color='purple')
ax.axhline(daily_revenue.mean(), color='green', linestyle='--', linewidth=2,
           label=f'Mean: R{daily_revenue.mean():.0f}')
ax.fill_between(range(len(daily_revenue)),
                daily_revenue.mean() - daily_revenue.std(),
                daily_revenue.mean() + daily_revenue.std(),
                alpha=0.2, color='green', label='±1 Std Dev')
ax.set_title(f'Daily Revenue Volatility (CV: {daily_revenue.std()/daily_revenue.mean():.1%})',
             fontsize=12, fontweight='bold')
ax.set_xlabel('Date')
ax.set_ylabel('Revenue (ZAR)')
ax.legend()
ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'insight5_risk_analysis.png', dpi=300, bbox_inches='tight')
print("   ✓ Created: insight5_risk_analysis.png")
plt.close()

conn.close()

print("\n" + "="*80)
print("ANALYSIS COMPLETE - 6 VISUALIZATIONS CREATED")
print("="*80)
print("\nFiles generated:")
print("  ✓ insight1_user_lifecycle.png - User engagement & activation")
print("  ✓ insight2_temporal_anomalies.png - Trading time patterns")
print("  ✓ insight3_tier_opportunities.png - Tier performance")
print("  ✓ insight4_cross_sell.png - Cross-pair engagement")
print("  ✓ insight5_risk_analysis.png - Revenue concentration & risk")
print("  ✓ insight6_predictive_indicators.png - Buy/sell balance")
print("\nAll visualizations saved to current directory!")
print("="*80)
