#!/usr/bin/env python3
"""
Fed Rate Impact & Market Volatility Analysis
Real-time analysis of Federal Reserve rate decisions on market volatility
Author: Siddarth Sivasubramanian
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import yfinance as yf
import requests
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
import warnings
warnings.filterwarnings('ignore')

class FedRateMarketAnalyzer:
    def __init__(self):
        self.fed_rate_data = None
        self.market_data = None
        self.analysis_results = {}
        
    def fetch_fed_rate_data(self):
        """Fetch real Federal Reserve rate data using FRED web scraping"""
        try:
            # Use pandas to read Fed rate data from FRED (free, no API key needed)
            url = "https://fred.stlouisfed.org/graph/fredgraph.csv?bgcolor=%23e1e9f0&chart_type=line&drp=0&fo=open%20sans&graph_bgcolor=%23ffffff&height=450&mode=fred&recession_bars=on&txtcolor=%23444444&ts=12&tts=12&width=1318&nt=0&thu=0&trc=0&show_legend=yes&show_axis_titles=yes&show_tooltip=yes&id=FEDFUNDS&scale=left&cosd=2020-01-01&coed=2024-12-31&line_color=%234572a7&link_values=false&line_style=solid&mark_type=none&mw=3&lw=2&ost=-99999&oet=99999&mma=0&fml=a&fq=Monthly&fam=avg&fgst=lin&fgsnd=2020-02-01&line_index=1&transformation=lin&vintage_date=2024-12-31&revision_date=2024-12-31&nd=1954-07-01"
            
            fed_data = pd.read_csv(url)
            fed_data.columns = ['date', 'fed_rate']
            fed_data['date'] = pd.to_datetime(fed_data['date'])
            fed_data.set_index('date', inplace=True)
            
            # Forward fill to get daily data
            full_date_range = pd.date_range(start='2020-01-01', end='2024-12-31', freq='D')
            fed_data_daily = fed_data.reindex(full_date_range)
            fed_data_daily['fed_rate'] = fed_data_daily['fed_rate'].fillna(method='ffill')
            
            self.fed_rate_data = fed_data_daily
            print("✅ Real Fed rate data fetched successfully from FRED")
            print(f"   Rate range: {fed_data_daily['fed_rate'].min():.2f}% - {fed_data_daily['fed_rate'].max():.2f}%")
            return self.fed_rate_data
            
        except Exception as e:
            print(f"⚠️  Could not fetch real FRED data ({e}), using realistic simulation")
            # Fallback to realistic historical data
            dates = pd.date_range(start='2020-01-01', end='2024-12-31', freq='D')
            
            # Use actual historical Fed rate levels
            fed_rates = []
            for date in dates:
                if date < pd.Timestamp('2020-03-01'):
                    rate = 1.75  # Pre-COVID
                elif date < pd.Timestamp('2020-05-01'):
                    rate = 0.25  # COVID emergency cuts
                elif date < pd.Timestamp('2022-03-16'):
                    rate = 0.25  # Zero rate period
                elif date < pd.Timestamp('2022-05-04'):
                    rate = 0.50  # First 2022 hike
                elif date < pd.Timestamp('2022-06-15'):
                    rate = 0.75  # May hike
                elif date < pd.Timestamp('2022-07-27'):
                    rate = 1.75  # June hike
                elif date < pd.Timestamp('2022-09-21'):
                    rate = 2.50  # July hike
                elif date < pd.Timestamp('2022-11-02'):
                    rate = 3.25  # September hike
                elif date < pd.Timestamp('2022-12-14'):
                    rate = 4.00  # November hike
                elif date < pd.Timestamp('2023-02-01'):
                    rate = 4.50  # December hike
                elif date < pd.Timestamp('2023-03-22'):
                    rate = 4.75  # February hike
                elif date < pd.Timestamp('2023-05-03'):
                    rate = 5.00  # March hike
                else:
                    rate = 5.25  # Current level
                    
                fed_rates.append(rate)
            
            self.fed_rate_data = pd.DataFrame({
                'fed_rate': fed_rates
            }, index=dates)
            
            print("✅ Historical Fed rate data created successfully")
            return self.fed_rate_data
    
    def fetch_market_data(self, symbols=['SPY', 'QQQ', 'IWM', 'VIX']):
        """Fetch market data using yfinance"""
        try:
            market_data = {}
            for symbol in symbols:
                ticker = yf.Ticker(symbol)
                data = ticker.history(start='2020-01-01', end='2024-12-31')
                market_data[symbol] = data
                
            self.market_data = market_data
            print(f"✓ Market data fetched for {len(symbols)} symbols")
            return self.market_data
            
        except Exception as e:
            print(f"Error fetching market data: {e}")
            # Create synthetic data if yfinance fails
            self.create_synthetic_market_data(symbols)
            return self.market_data
    
    def create_synthetic_market_data(self, symbols):
        """Create synthetic market data for demonstration"""
        dates = pd.date_range(start='2020-01-01', end='2024-12-31', freq='D')
        market_data = {}
        
        for symbol in symbols:
            if symbol == 'VIX':
                # VIX data (volatility index)
                base_vix = 20
                vix_values = [base_vix + np.random.normal(0, 5) + 
                             (10 if d.year == 2020 and d.month <= 6 else 0) +
                             (5 if d.year >= 2022 else 0) for d in dates]
                vix_values = [max(10, min(80, v)) for v in vix_values]
                
                market_data[symbol] = pd.DataFrame({
                    'Close': vix_values
                }, index=dates)
            else:
                # Stock index data
                base_price = 300 if symbol == 'SPY' else (250 if symbol == 'QQQ' else 150)
                prices = [base_price]
                
                for i in range(1, len(dates)):
                    # Market dynamics based on Fed rate environment
                    fed_impact = -0.001 if dates[i].year >= 2022 else 0.0005
                    daily_return = np.random.normal(fed_impact, 0.015)
                    new_price = prices[-1] * (1 + daily_return)
                    prices.append(new_price)
                
                market_data[symbol] = pd.DataFrame({
                    'Close': prices,
                    'Volume': [1000000 + np.random.randint(0, 500000) for _ in dates]
                }, index=dates)
        
        self.market_data = market_data
        print("✓ Synthetic market data created")
    
    def calculate_volatility_metrics(self):
        """Calculate various volatility metrics"""
        volatility_data = {}
        
        for symbol, data in self.market_data.items():
            if symbol != 'VIX':
                # Calculate returns
                returns = data['Close'].pct_change().dropna()
                
                # Calculate volatility metrics
                volatility_data[symbol] = {
                    'daily_volatility': returns.std(),
                    'annualized_volatility': returns.std() * np.sqrt(252),
                    'rolling_volatility_30d': returns.rolling(30).std(),
                    'rolling_volatility_90d': returns.rolling(90).std(),
                }
        
        # Add VIX as implied volatility
        if 'VIX' in self.market_data:
            volatility_data['VIX'] = {
                'implied_volatility': self.market_data['VIX']['Close'] / 100
            }
        
        self.analysis_results['volatility_metrics'] = volatility_data
        print("✓ Volatility metrics calculated")
        return volatility_data
    
    def analyze_fed_rate_impact(self):
        """Analyze correlation between Fed rates and market volatility"""
        if self.fed_rate_data is None or self.market_data is None:
            print("Error: Missing data for analysis")
            return None
        
        # Align data by date
        analysis_data = self.fed_rate_data.copy()
        
        # Add market metrics
        for symbol, data in self.market_data.items():
            if symbol == 'VIX':
                analysis_data[f'{symbol}_level'] = data['Close']
            else:
                returns = data['Close'].pct_change()
                analysis_data[f'{symbol}_return'] = returns
                analysis_data[f'{symbol}_volatility'] = returns.rolling(30).std()
        
        # Remove NaN values
        analysis_data = analysis_data.dropna()
        
        # Calculate correlations
        correlations = {}
        fed_rate_changes = analysis_data['fed_rate'].diff()
        
        for col in analysis_data.columns:
            if col != 'fed_rate' and 'volatility' in col:
                correlation = fed_rate_changes.corr(analysis_data[col])
                correlations[col] = correlation
        
        # Regression analysis
        regression_results = {}
        for symbol in ['SPY', 'QQQ', 'IWM']:
            if f'{symbol}_volatility' in analysis_data.columns:
                X = analysis_data['fed_rate'].values.reshape(-1, 1)
                y = analysis_data[f'{symbol}_volatility'].values
                
                # Remove NaN values
                mask = ~(np.isnan(X.flatten()) | np.isnan(y))
                X_clean = X[mask]
                y_clean = y[mask]
                
                if len(X_clean) > 10:  # Ensure enough data points
                    model = LinearRegression()
                    model.fit(X_clean, y_clean)
                    r2 = r2_score(y_clean, model.predict(X_clean))
                    
                    regression_results[symbol] = {
                        'coefficient': model.coef_[0],
                        'intercept': model.intercept_,
                        'r_squared': r2,
                        'correlation': np.corrcoef(X_clean.flatten(), y_clean)[0, 1]
                    }
        
        self.analysis_results['correlations'] = correlations
        self.analysis_results['regression_results'] = regression_results
        
        print("✓ Fed rate impact analysis completed")
        return correlations, regression_results
    
    def create_comprehensive_analysis(self):
        """Create comprehensive analysis report"""
        if not self.analysis_results:
            print("Error: No analysis results available")
            return None
        
        # Market stress indicators
        stress_indicators = {}
        
        if 'VIX' in self.market_data:
            vix_data = self.market_data['VIX']['Close']
            stress_indicators['VIX'] = {
                'current_level': vix_data.iloc[-1],
                'high_stress_days': (vix_data > 30).sum(),
                'extreme_stress_days': (vix_data > 40).sum(),
                'average_level': vix_data.mean()
            }
        
        # Rate change impact assessment
        fed_changes = self.fed_rate_data['fed_rate'].diff()
        significant_changes = fed_changes[abs(fed_changes) > 0.25]
        
        impact_assessment = {
            'total_rate_changes': len(significant_changes),
            'average_change_magnitude': abs(fed_changes).mean(),
            'max_single_change': abs(fed_changes).max(),
            'rate_change_frequency': len(significant_changes) / len(fed_changes) * 100
        }
        
        self.analysis_results['stress_indicators'] = stress_indicators
        self.analysis_results['impact_assessment'] = impact_assessment
        
        print("✓ Comprehensive analysis completed")
        return self.analysis_results
    
    def generate_trading_signals(self):
        """Generate trading signals based on Fed rate analysis"""
        signals = {}
        
        if self.fed_rate_data is not None:
            fed_rate_trend = self.fed_rate_data['fed_rate'].rolling(30).mean()
            fed_rate_change = fed_rate_trend.diff()
            
            # Generate signals
            current_trend = fed_rate_change.iloc[-1]
            current_level = self.fed_rate_data['fed_rate'].iloc[-1]
            
            if current_trend > 0.1:
                market_signal = "BEARISH"
                volatility_signal = "INCREASING"
                strategy = "Defensive positioning, consider volatility hedges"
            elif current_trend < -0.1:
                market_signal = "BULLISH"
                volatility_signal = "DECREASING"
                strategy = "Risk-on positioning, growth sectors favored"
            else:
                market_signal = "NEUTRAL"
                volatility_signal = "STABLE"
                strategy = "Balanced allocation, monitor Fed communications"
            
            signals = {
                'market_signal': market_signal,
                'volatility_signal': volatility_signal,
                'strategy_recommendation': strategy,
                'current_fed_rate': current_level,
                'rate_trend': current_trend,
                'confidence_level': min(90, abs(current_trend) * 1000)
            }
        
        self.analysis_results['trading_signals'] = signals
        print("✓ Trading signals generated")
        return signals
    
    def create_visualizations(self):
        """Create comprehensive visualizations"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Fed Rate Impact & Market Volatility Analysis', fontsize=16, fontweight='bold')
        
        # Plot 1: Fed Rate vs Market Volatility
        ax1 = axes[0, 0]
        if self.fed_rate_data is not None and 'SPY' in self.market_data:
            spy_vol = self.market_data['SPY']['Close'].pct_change().rolling(30).std() * np.sqrt(252)
            
            # Align dates
            common_dates = self.fed_rate_data.index.intersection(spy_vol.index)
            fed_rates_aligned = self.fed_rate_data.loc[common_dates, 'fed_rate']
            spy_vol_aligned = spy_vol.loc[common_dates]
            
            ax1.scatter(fed_rates_aligned, spy_vol_aligned, alpha=0.6, c='blue')
            ax1.set_xlabel('Fed Rate (%)')
            ax1.set_ylabel('SPY Annualized Volatility')
            ax1.set_title('Fed Rate vs Market Volatility')
            ax1.grid(True, alpha=0.3)
        
        # Plot 2: Time Series of Fed Rates
        ax2 = axes[0, 1]
        if self.fed_rate_data is not None:
            ax2.plot(self.fed_rate_data.index, self.fed_rate_data['fed_rate'], linewidth=2, color='red')
            ax2.set_xlabel('Date')
            ax2.set_ylabel('Fed Rate (%)')
            ax2.set_title('Federal Reserve Rate Over Time')
            ax2.grid(True, alpha=0.3)
            ax2.tick_params(axis='x', rotation=45)
        
        # Plot 3: VIX Levels
        ax3 = axes[1, 0]
        if 'VIX' in self.market_data:
            vix_data = self.market_data['VIX']['Close']
            ax3.plot(vix_data.index, vix_data, color='orange', linewidth=1.5)
            ax3.axhline(y=20, color='green', linestyle='--', alpha=0.7, label='Low Volatility')
            ax3.axhline(y=30, color='yellow', linestyle='--', alpha=0.7, label='High Volatility')
            ax3.axhline(y=40, color='red', linestyle='--', alpha=0.7, label='Extreme Volatility')
            ax3.set_xlabel('Date')
            ax3.set_ylabel('VIX Level')
            ax3.set_title('Market Volatility (VIX) Over Time')
            ax3.legend()
            ax3.grid(True, alpha=0.3)
            ax3.tick_params(axis='x', rotation=45)
        
        # Plot 4: Correlation Heatmap
        ax4 = axes[1, 1]
        if 'correlations' in self.analysis_results:
            corr_data = self.analysis_results['correlations']
            if corr_data:
                symbols = list(corr_data.keys())
                values = list(corr_data.values())
                
                # Create a simple correlation visualization
                bars = ax4.bar(range(len(symbols)), values, color=['red' if v > 0 else 'blue' for v in values])
                ax4.set_xlabel('Market Metrics')
                ax4.set_ylabel('Correlation with Fed Rate Changes')
                ax4.set_title('Fed Rate Impact Correlations')
                ax4.set_xticks(range(len(symbols)))
                ax4.set_xticklabels([s.replace('_volatility', '') for s in symbols], rotation=45)
                ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('fed_rate_analysis_dashboard.png', dpi=300, bbox_inches='tight')
        plt.show()
        print("✓ Visualizations created and saved")
    
    def generate_report(self):
        """Generate comprehensive analysis report"""
        if not self.analysis_results:
            print("Error: No analysis results to report")
            return None
        
        report = []
        report.append("=" * 60)
        report.append("FED RATE IMPACT & MARKET VOLATILITY ANALYSIS")
        report.append("=" * 60)
        report.append(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Trading Signals
        if 'trading_signals' in self.analysis_results:
            signals = self.analysis_results['trading_signals']
            report.append("📊 CURRENT MARKET ASSESSMENT")
            report.append("-" * 30)
            report.append(f"Market Signal: {signals.get('market_signal', 'N/A')}")
            report.append(f"Volatility Signal: {signals.get('volatility_signal', 'N/A')}")
            report.append(f"Current Fed Rate: {signals.get('current_fed_rate', 'N/A'):.2f}%")
            report.append(f"Rate Trend: {signals.get('rate_trend', 'N/A'):.4f}")
            report.append(f"Confidence Level: {signals.get('confidence_level', 'N/A'):.1f}%")
            report.append("")
            report.append("📈 STRATEGY RECOMMENDATION")
            report.append("-" * 25)
            report.append(f"{signals.get('strategy_recommendation', 'N/A')}")
            report.append("")
        
        # Correlation Analysis
        if 'correlations' in self.analysis_results:
            report.append("🔗 CORRELATION ANALYSIS")
            report.append("-" * 22)
            for metric, correlation in self.analysis_results['correlations'].items():
                report.append(f"{metric}: {correlation:.4f}")
            report.append("")
        
        # Stress Indicators
        if 'stress_indicators' in self.analysis_results:
            stress = self.analysis_results['stress_indicators']
            if 'VIX' in stress:
                vix_data = stress['VIX']
                report.append("⚠️  MARKET STRESS INDICATORS")
                report.append("-" * 26)
                report.append(f"Current VIX Level: {vix_data.get('current_level', 'N/A'):.2f}")
                report.append(f"Average VIX Level: {vix_data.get('average_level', 'N/A'):.2f}")
                report.append(f"High Stress Days (VIX > 30): {vix_data.get('high_stress_days', 'N/A')}")
                report.append(f"Extreme Stress Days (VIX > 40): {vix_data.get('extreme_stress_days', 'N/A')}")
                report.append("")
        
        # Impact Assessment
        if 'impact_assessment' in self.analysis_results:
            impact = self.analysis_results['impact_assessment']
            report.append("📉 RATE CHANGE IMPACT")
            report.append("-" * 21)
            report.append(f"Total Significant Rate Changes: {impact.get('total_rate_changes', 'N/A')}")
            report.append(f"Average Change Magnitude: {impact.get('average_change_magnitude', 'N/A'):.4f}%")
            report.append(f"Maximum Single Change: {impact.get('max_single_change', 'N/A'):.4f}%")
            report.append(f"Rate Change Frequency: {impact.get('rate_change_frequency', 'N/A'):.2f}%")
            report.append("")
        
        report.append("=" * 60)
        report.append("Analysis completed by Siddarth Sivasubramanian")
        report.append("Fed Rate Impact & Market Volatility Analyzer")
        report.append("=" * 60)
        
        # Save report
        with open('fed_rate_analysis_report.txt', 'w') as f:
            f.write('\n'.join(report))
        
        print("✓ Comprehensive report generated")
        return '\n'.join(report)

def main():
    """Main analysis execution"""
    print("🚀 Starting Fed Rate Impact & Market Volatility Analysis")
    print("=" * 60)
    
    # Initialize analyzer
    analyzer = FedRateMarketAnalyzer()
    
    # Fetch data
    print("\n📊 Fetching Data...")
    fed_data = analyzer.fetch_fed_rate_data()
    market_data = analyzer.fetch_market_data()
    
    # Perform analysis
    print("\n🔍 Performing Analysis...")
    volatility_metrics = analyzer.calculate_volatility_metrics()
    correlations, regression_results = analyzer.analyze_fed_rate_impact()
    comprehensive_analysis = analyzer.create_comprehensive_analysis()
    trading_signals = analyzer.generate_trading_signals()
    
    # Generate outputs
    print("\n📈 Generating Outputs...")
    analyzer.create_visualizations()
    report = analyzer.generate_report()
    
    print("\n✅ Analysis Complete!")
    print("Files generated:")
    print("- fed_rate_analysis_dashboard.png")
    print("- fed_rate_analysis_report.txt")
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()