import React, { useEffect, useState } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  CircularProgress,
  Chip,
  Alert
} from '@mui/material';
import {
  Warning,
  Error,
  CheckCircle,
  TrendingUp,
  Speed,
  Timeline
} from '@mui/icons-material';
import { alertsService } from '../services/alertsService';
import { predictionsService } from '../services/predictionsService';

const Dashboard = () => {
  const [dashboardData, setDashboardData] = useState({
    alerts: { count: 0, critical: 0, warning: 0, healthy: 0 },
    predictions: { risk_score: 0, risk_level: 'low' },
    loading: true,
    error: null
  });

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setDashboardData(prev => ({ ...prev, loading: true, error: null }));
      
      // Fetch alerts data
      const alertsResponse = await alertsService.getAlerts();
      const alerts = alertsResponse.data.alerts;
      
      // Calculate alert statistics
      const alertStats = {
        count: alerts.length,
        critical: alerts.filter(a => a.severity === 'critical').length,
        warning: alerts.filter(a => a.severity === 'warning').length,
        healthy: alerts.filter(a => a.severity === 'healthy').length
      };

      // Fetch recent predictions
      const predictionsResponse = await predictionsService.getHistoricalAnalysis();
      const predictions = predictionsResponse.data;

      setDashboardData({
        alerts: alertStats,
        predictions: {
          risk_score: predictions.trend_analysis.last_30_days.success_rate / 100,
          risk_level: predictions.trend_analysis.last_30_days.success_rate > 90 ? 'low' : 'medium'
        },
        loading: false,
        error: null
      });
    } catch (error) {
      setDashboardData(prev => ({
        ...prev,
        loading: false,
        error: 'Failed to load dashboard data'
      }));
    }
  };

  const getAlertIcon = (severity) => {
    switch (severity) {
      case 'critical':
        return <Error color="error" />;
      case 'warning':
        return <Warning color="warning" />;
      default:
        return <CheckCircle color="success" />;
    }
  };

  const getRiskColor = (riskLevel) => {
    switch (riskLevel) {
      case 'high':
        return 'error';
      case 'medium':
        return 'warning';
      default:
        return 'success';
    }
  };

  if (dashboardData.loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  if (dashboardData.error) {
    return (
      <Box m={2}>
        <Alert severity="error">{dashboardData.error}</Alert>
      </Box>
    );
  }

  return (
    <Box p={3}>
      <Typography variant="h4" component="h1" gutterBottom>
        Infrastructure Alert Analyzer Dashboard
      </Typography>
      
      <Grid container spacing={3}>
        {/* System Health Overview */}
        <Grid item xs={12} md={6} lg={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" mb={2}>
                <Speed color="primary" />
                <Typography variant="h6" component="h2" ml={1}>
                  System Health
                </Typography>
              </Box>
              <Typography variant="h4" color="primary">
                {dashboardData.alerts.healthy > dashboardData.alerts.critical ? 'Good' : 'Alert'}
              </Typography>
              <Typography variant="body2" color="textSecondary">
                {dashboardData.alerts.count} total services monitored
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Active Alerts */}
        <Grid item xs={12} md={6} lg={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" mb={2}>
                {getAlertIcon(dashboardData.alerts.critical > 0 ? 'critical' : 'warning')}
                <Typography variant="h6" component="h2" ml={1}>
                  Active Alerts
                </Typography>
              </Box>
              <Typography variant="h4" color="error">
                {dashboardData.alerts.critical + dashboardData.alerts.warning}
              </Typography>
              <Box mt={1}>
                <Chip 
                  label={`${dashboardData.alerts.critical} Critical`} 
                  color="error" 
                  size="small" 
                  sx={{ mr: 1 }} 
                />
                <Chip 
                  label={`${dashboardData.alerts.warning} Warning`} 
                  color="warning" 
                  size="small" 
                />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Deployment Risk */}
        <Grid item xs={12} md={6} lg={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" mb={2}>
                <TrendingUp color="secondary" />
                <Typography variant="h6" component="h2" ml={1}>
                  Deployment Risk
                </Typography>
              </Box>
              <Typography variant="h4" color={getRiskColor(dashboardData.predictions.risk_level)}>
                {(dashboardData.predictions.risk_score * 100).toFixed(1)}%
              </Typography>
              <Chip 
                label={dashboardData.predictions.risk_level.toUpperCase()} 
                color={getRiskColor(dashboardData.predictions.risk_level)}
                size="small"
              />
            </CardContent>
          </Card>
        </Grid>

        {/* Mean Time to Resolution */}
        <Grid item xs={12} md={6} lg={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" mb={2}>
                <Timeline color="info" />
                <Typography variant="h6" component="h2" ml={1}>
                  MTTR
                </Typography>
              </Box>
              <Typography variant="h4" color="info">
                23.5m
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Mean Time to Resolution
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Recent Activity */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" component="h2" gutterBottom>
                Recent Activity
              </Typography>
              <Box>
                <Alert severity="info" sx={{ mb: 2 }}>
                  Graph analysis identified 3 related alerts in the web tier
                </Alert>
                <Alert severity="success" sx={{ mb: 2 }}>
                  ML model predicted successful deployment for release v2.1.3
                </Alert>
                <Alert severity="warning">
                  High memory usage detected in cache-server-01
                </Alert>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;
