import axios from "axios";

const DEFAULT_AGENT_URL = "http://localhost:8000";

export async function postToAgent(envVarName, endpoint, payload, fallbackValue) {
  const baseUrl =
    process.env[envVarName] || process.env.AGENT_API_URL || DEFAULT_AGENT_URL;

  try {
    const response = await axios.post(`${baseUrl}${endpoint}`, payload, {
      timeout: 30000,
    });
    return response.data;
  } catch (err) {
    console.error(`Agent API call failed (${endpoint}):`, err.message);
    return fallbackValue;
  }
}
