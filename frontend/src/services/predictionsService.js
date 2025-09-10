import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

export const predictionsService = {
  // Predict deployment risk
  predictDeploymentRisk: (deploymentData) => {
    return axios.post(`${API_BASE_URL}/predictions/deployment-risk`, deploymentData);
  },

  // Get historical analysis
  getHistoricalAnalysis: () => {
    return axios.get(`${API_BASE_URL}/predictions/historical-analysis`);
  },

  // Get model metrics
  getModelMetrics: () => {
    return axios.get(`${API_BASE_URL}/predictions/model-metrics`);
  }
};

export default predictionsService;
