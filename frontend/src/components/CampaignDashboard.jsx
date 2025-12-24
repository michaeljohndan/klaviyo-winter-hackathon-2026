import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, LineElement, PointElement, Title, Tooltip, Legend } from 'chart.js';
import { Bar, Line } from 'react-chartjs-2';
import './CampaignDashboard.css';

// Register ChartJS components
ChartJS.register(CategoryScale, LinearScale, BarElement, LineElement, PointElement, Title, Tooltip, Legend);

function CampaignDashboard({ data }) {
  const { campaigns, analysis, summary_stats } = data;

  // Chart configurations
  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: false,
      },
      tooltip: {
        backgroundColor: '#1a1a24',
        titleColor: '#e8e8ec',
        bodyColor: '#a8a8b4',
        borderColor: '#2a2a38',
        borderWidth: 1,
        padding: 12,
        displayColors: false,
        callbacks: {
          label: (context) => {
            const value = context.parsed.y;
            return `${(value * 100).toFixed(2)}%`;
          }
        }
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        ticks: {
          color: '#6a6a78',
          callback: (value) => `${(value * 100).toFixed(0)}%`
        },
        grid: {
          color: '#2a2a38',
        }
      },
      x: {
        ticks: {
          color: '#6a6a78',
          maxRotation: 45,
          minRotation: 45
        },
        grid: {
          display: false
        }
      }
    }
  };

  // Open Rate Chart Data
  const openRateData = {
    labels: campaigns.map(c => c.name.substring(0, 20) + (c.name.length > 20 ? '...' : '')),
    datasets: [{
      label: 'Open Rate',
      data: campaigns.map(c => c.metrics.open_rate),
      backgroundColor: 'rgba(245, 166, 35, 0.8)',
      borderColor: 'rgba(245, 166, 35, 1)',
      borderWidth: 0,
      borderRadius: 4,
    }]
  };

  // Click Rate Chart Data
  const clickRateData = {
    labels: campaigns.map(c => c.name.substring(0, 20) + (c.name.length > 20 ? '...' : '')),
    datasets: [{
      label: 'Click Rate',
      data: campaigns.map(c => c.metrics.click_rate),
      backgroundColor: 'rgba(74, 222, 128, 0.8)',
      borderColor: 'rgba(74, 222, 128, 1)',
      borderWidth: 0,
      borderRadius: 4,
    }]
  };

  return (
    <div className="dashboard">
      {/* Summary Stats */}
      <section className="stats-section">
        <h2 className="section-title">Campaign Overview</h2>
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-label">Total Campaigns</div>
            <div className="stat-value">{summary_stats.total_campaigns}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Total Recipients</div>
            <div className="stat-value">{summary_stats.total_recipients.toLocaleString()}</div>
          </div>
          <div className="stat-card stat-highlight">
            <div className="stat-label">Avg. Open Rate</div>
            <div className="stat-value">{(summary_stats.avg_open_rate * 100).toFixed(2)}%</div>
            <div className="stat-benchmark">Industry avg: 15-25%</div>
          </div>
          <div className="stat-card stat-highlight">
            <div className="stat-label">Avg. Click Rate</div>
            <div className="stat-value">{(summary_stats.avg_click_rate * 100).toFixed(2)}%</div>
            <div className="stat-benchmark">Industry avg: 2-5%</div>
          </div>
        </div>
      </section>

      {/* AI Analysis */}
      <section className="analysis-section">
        <h2 className="section-title">AI-Powered Insights</h2>
        
        <div className="analysis-card summary-card">
          <div className="card-header">
            <h3 className="card-title">Executive Summary</h3>
          </div>
          <p className="summary-text">{analysis.overall_summary}</p>
        </div>

        <div className="analysis-grid">
          <div className="analysis-card">
            <div className="card-header">
              <h3 className="card-title">Key Insights</h3>
              <div className="card-icon insights-icon">💡</div>
            </div>
            <ul className="insight-list">
              {analysis.key_insights.map((insight, idx) => (
                <li key={idx} className="insight-item">
                  <span className="insight-number">{idx + 1}</span>
                  <span className="insight-text">{insight}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="analysis-card">
            <div className="card-header">
              <h3 className="card-title">Recommendations</h3>
              <div className="card-icon recommendations-icon">🎯</div>
            </div>
            <ul className="insight-list">
              {analysis.recommendations.map((rec, idx) => (
                <li key={idx} className="insight-item recommendation-item">
                  <span className="insight-number">{idx + 1}</span>
                  <span className="insight-text">{rec}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="analysis-grid">
          <div className="analysis-card">
            <div className="card-header">
              <h3 className="card-title">What's Working</h3>
              <div className="card-icon success-icon">✓</div>
            </div>
            <p className="analysis-text">{analysis.best_performing}</p>
          </div>

          <div className="analysis-card">
            <div className="card-header">
              <h3 className="card-title">Areas for Improvement</h3>
              <div className="card-icon warning-icon">⚠</div>
            </div>
            <p className="analysis-text">{analysis.areas_for_improvement}</p>
          </div>
        </div>
      </section>

      {/* Charts */}
      <section className="charts-section">
        <h2 className="section-title">Performance Metrics</h2>
        
        <div className="charts-grid">
          <div className="chart-card">
            <h3 className="chart-title">Open Rates by Campaign</h3>
            <div className="chart-container">
              <Bar data={openRateData} options={chartOptions} />
            </div>
          </div>

          <div className="chart-card">
            <h3 className="chart-title">Click Rates by Campaign</h3>
            <div className="chart-container">
              <Bar data={clickRateData} options={chartOptions} />
            </div>
          </div>
        </div>
      </section>

      {/* Campaign Details Table */}
      <section className="table-section">
        <h2 className="section-title">Campaign Details</h2>
        <div className="table-container">
          <table className="campaign-table">
            <thead>
              <tr>
                <th>Campaign Name</th>
                <th>Subject Line</th>
                <th>Recipients</th>
                <th>Open Rate</th>
                <th>Click Rate</th>
                <th>Unsubscribes</th>
              </tr>
            </thead>
            <tbody>
              {campaigns.map((campaign) => (
                <tr key={campaign.id}>
                  <td className="campaign-name">{campaign.name}</td>
                  <td className="campaign-subject">{campaign.subject}</td>
                  <td className="metric-value">{campaign.metrics.recipients.toLocaleString()}</td>
                  <td className="metric-value">
                    <span className={`rate-badge ${campaign.metrics.open_rate > 0.20 ? 'rate-good' : campaign.metrics.open_rate > 0.15 ? 'rate-ok' : 'rate-poor'}`}>
                      {(campaign.metrics.open_rate * 100).toFixed(2)}%
                    </span>
                  </td>
                  <td className="metric-value">
                    <span className={`rate-badge ${campaign.metrics.click_rate > 0.03 ? 'rate-good' : campaign.metrics.click_rate > 0.02 ? 'rate-ok' : 'rate-poor'}`}>
                      {(campaign.metrics.click_rate * 100).toFixed(2)}%
                    </span>
                  </td>
                  <td className="metric-value">{campaign.metrics.unsubscribes}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

export default CampaignDashboard;
