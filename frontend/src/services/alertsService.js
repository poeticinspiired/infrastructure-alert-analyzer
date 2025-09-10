import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

export const alertsService = {
  // Get all alerts
  getAlerts: () => {
    return axios.get(`${API_BASE_URL}/alerts/`);
  },

  // Get grouped alerts
  getGroupedAlerts: () => {
    return axios.get(`${API_BASE_URL}/alerts/grouped`);
  },

  // Get alert details
  getAlertDetails: (alertId) => {
    return axios.get(`${API_BASE_URL}/alerts/${alertId}`);
  },

  // Analyze root cause
  analyzeRootCause: (alertIds) => {
    return axios.post(`${API_BASE_URL}/alerts/root-cause`, {
      alert_ids: alertIds
    });
  }
};

export default alertsService;
