import { postToAgent } from "./agent.service.js";

export async function predictIntentAPI(text) {
  const data = await postToAgent(
    "INTENT_API_URL",
    "/predict_intent",
    { query: text },
    { intent: "unknown" }
  );
  return data.intent || "unknown";
}
