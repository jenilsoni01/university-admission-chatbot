import Session from "../models/session.model.js";
import { predictIntentAPI } from "../services/intent.service.js";
import { callRAGModelAPI } from "../services/rag.service.js";
import { extractSlotsFromText } from "../services/slot.service.js";
import {
  checkSlotsComplete,
  createEmptySlots,
  formatLogsAsString,
  getNextEmptySlot,
  slotQuestions,
} from "../utils/slot.utils.js";

function flattenExtractedSlots(rawSlots) {
  if (!Array.isArray(rawSlots)) return {};

  const flatSlots = {};
  for (const item of rawSlots) {
    if (item?.slot_name && item.value !== undefined && item.value !== null) {
      flatSlots[item.slot_name] = item.value;
    }
  }
  return flatSlots;
}

export async function startChat(req, res) {
  try {
    const { userId } = req.body;
    if (!userId) {
      return res.status(400).json({ error: "userId is required" });
    }

    let session = await Session.findOne({ userId });
    if (!session) {
      session = new Session({ userId });
      await session.save();
    }

    return res.json({
      message: "Session started",
      sessionId: session._id,
      text: "Welcome to the Gujarat University Admission Chatbot! You can ask any question about Gujarat University and its colleges.",
    });
  } catch (error) {
    console.error("startChat error:", error);
    return res.status(500).json({ error: "Internal server error" });
  }
}

export async function handleMessage(req, res) {
  try {
    const { sessionId, text } = req.body;
    if (!sessionId || typeof text !== "string") {
      return res.status(400).json({ error: "sessionId and text are required" });
    }

    const session = await Session.findById(sessionId);
    if (!session) {
      return res.status(404).json({ error: "Session not found" });
    }

    const pendingSlot = getNextEmptySlot(session.slots);
    const lastQuestion =
      session.log.length > 0 && pendingSlot
        ? slotQuestions[pendingSlot]
        : "User Query";

    const combinedText = `Question: ${lastQuestion}\nAnswer: ${text}\nExtract relevant slots based on the question and answer.`;
    const slotApiResult = await extractSlotsFromText(combinedText);
    const extractedSlots = flattenExtractedSlots(slotApiResult?.slots);

    let updated = false;
    const newSlots = { ...session.slots };

    for (const [slotName, value] of Object.entries(extractedSlots)) {
      const cleanValue = value?.toString().trim();
      if (!cleanValue || !(slotName in newSlots)) continue;

      if (newSlots[slotName] !== cleanValue) {
        newSlots[slotName] = cleanValue;
        updated = true;
      }
    }

    if (updated) {
      session.slots = newSlots;
      session.markModified("slots");
    }

    session.log.push({
      question: lastQuestion,
      answer: text,
    });
    await session.save();

    const nextSlot = getNextEmptySlot(session.slots);
    const allFilled = checkSlotsComplete(session.slots);

    if (allFilled) {
      session.isComplete = true;

      const intentText = Object.values(session.slots).join(" ");
      const intentResult = await predictIntentAPI(intentText);
      session.intent = JSON.stringify(intentResult);

      const payload = {
        userId: session.userId.toString(),
        user_query: intentText,
        slots: session.slots,
        intent: session.intent,
        logs: formatLogsAsString(session.log),
      };

      const ragAnswer = await callRAGModelAPI(payload);
      session.api_response = ragAnswer;
      await session.save();

      return res.json({
        reply: "All slots are filled! Here are your results:",
        rag_answer: ragAnswer,
        sessionId: session._id,
      });
    }

    const question = nextSlot
      ? slotQuestions[nextSlot]
      : "Thank you. Processing...";

    return res.json({
      reply: "Got it! I've updated your information.",
      next_question: question,
      sessionId: session._id,
      current_slots: session.slots,
    });
  } catch (error) {
    console.error("handleMessage error:", error);
    return res.status(500).json({ error: "Internal server error" });
  }
}

export async function resetSession(req, res) {
  try {
    const { sessionId } = req.body;
    if (!sessionId) {
      return res.status(400).json({ error: "sessionId is required" });
    }

    const session = await Session.findById(sessionId);
    if (!session) {
      return res.status(404).json({ error: "Session not found" });
    }

    session.slots = createEmptySlots();
    session.markModified("slots");
    session.log = [];
    session.intent = "";
    session.api_response = null;
    session.isComplete = false;

    await session.save();
    return res.json({
      message: "Session reset",
      next_question: slotQuestions[Object.keys(session.slots)[0]],
    });
  } catch (error) {
    console.error("resetSession error:", error);
    return res.status(500).json({ error: "Internal server error" });
  }
}

export async function getUserSlots(req, res) {
  try {
    const { userId } = req.params;
    if (!userId) {
      return res.status(400).json({ error: "userId is required" });
    }

    const session = await Session.findOne({ userId });
    if (!session) {
      return res.status(404).json({ error: "Session not found" });
    }

    return res.json({ userId: session.userId, slots: session.slots });
  } catch (error) {
    console.error("getUserSlots error:", error);
    return res.status(500).json({ error: "Internal server error" });
  }
}

export async function getSessionLogsAsString(req, res) {
  try {
    const { userId } = req.params;
    if (!userId) {
      return res.status(400).json({ error: "userId is required" });
    }

    const session = await Session.findOne({ userId });
    if (!session) {
      return res.status(404).json({ error: "Session not found" });
    }

    return res.json({
      userId: session.userId,
      logs: formatLogsAsString(session.log),
    });
  } catch (error) {
    console.error("getSessionLogsAsString error:", error);
    return res.status(500).json({ error: "Internal server error" });
  }
}

export async function getSessionIntent(req, res) {
  try {
    const { userId } = req.params;
    if (!userId) {
      return res.status(400).json({ error: "userId is required" });
    }

    const session = await Session.findOne({ userId });
    if (!session) {
      return res.status(404).json({ error: "Session not found" });
    }

    return res.json({
      userId: session.userId,
      intent: session.intent || "No intent found",
    });
  } catch (error) {
    console.error("getSessionIntent error:", error);
    return res.status(500).json({ error: "Internal server error" });
  }
}
