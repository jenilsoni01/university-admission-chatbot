import { postToAgent } from "./agent.service.js";

export async function callRAGModelAPI(payload) {
  return postToAgent("RAG_API_URL", "/query", payload, {
    answer: "RAG API failed",
    context_used: {},
  });
}
