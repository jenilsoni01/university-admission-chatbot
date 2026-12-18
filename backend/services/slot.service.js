import { postToAgent } from "./agent.service.js";

export async function extractSlotsFromText(text) {
  return postToAgent(
    "SLOT_API_URL",
    "/extract_slots",
    { query: text },
    { slots: [] }
  );
}
