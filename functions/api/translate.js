/**
 * Cloudflare Pages Function: POST /api/translate
 * Secure Edge Proxy for OpenAI Translation Engine.
 * Supports GPT-4o-mini with fallback chain (gpt-4o, gpt-3.5-turbo)
 * and dual authentication (Cloudflare Secret OPENAI_API_KEY or Client Request Key).
 * Returns strict HTTP errors when no API key is present or translation fails (no offline mock fallback).
 */

import { jsonResponse } from "./utils/firebase-config.js";

export async function onRequestPost(context) {
  const env = context.env || {};

  let body;
  try {
    body = await context.request.json();
  } catch {
    return jsonResponse({ success: false, error: "Invalid JSON request" }, 400);
  }

  const {
    texts = {},
    target_locale = "es",
    language_name = "Spanish",
    api_key: clientApiKey
  } = body;

  const apiKey = (clientApiKey || env.OPENAI_API_KEY || env.GEMINI_API_KEY || "").trim();

  const entries = Object.entries(texts);
  if (entries.length === 0) {
    return jsonResponse({ success: true, translations: {} });
  }

  if (!apiKey) {
    return jsonResponse({
      success: false,
      error: "No OpenAI API key configured. Set OPENAI_API_KEY in Cloudflare Pages environment variables or enter your key in the portal.",
      locale: target_locale
    }, 400);
  }

  const candidateModels = ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"];

  let lastError = null;
  let successfulModel = null;
  let transMap = null;

  const systemPrompt = `You are an expert mobile localization engine for the EthOS research platform.
Translate the following English UI strings into ${language_name} (${target_locale}).

Strict Rules:
1. Preserve all ICU and printf format string placeholders exactly as they appear (e.g. {count}, {completed}, {total}, {timestamp}, {version}, %1$s, %@, %d).
2. Do NOT translate proper nouns and brand names: 'EthOS'.
3. Keep translations concise, natural, and accurate for mobile UI buttons, banners, and labels.
4. Return ONLY a valid JSON object matching this schema:
{
  "translations": {
    "<key>": "<translated_text>"
  }
}`;

  for (const model of candidateModels) {
    try {
      const resp = await fetch("https://api.openai.com/v1/chat/completions", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${apiKey}`,
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          model,
          messages: [
            { role: "system", content: systemPrompt },
            { role: "user", content: `Strings to translate:\n${JSON.stringify(texts, null, 2)}` }
          ],
          response_format: { type: "json_object" },
          temperature: 0.1
        })
      });

      if (!resp.ok) {
        const errBody = await resp.text();
        lastError = new Error(`${model} returned HTTP ${resp.status}: ${errBody}`);
        if (resp.status === 404 || resp.status === 429) {
          continue;
        }
        throw lastError;
      }

      const data = await resp.json();
      const content = data.choices?.[0]?.message?.content;
      if (!content) {
        throw new Error(`Empty content returned by ${model}`);
      }

      let cleaned = content.trim();
      if (cleaned.startsWith("```")) {
        cleaned = cleaned.replace(/^```(?:json)?\s*/i, "").replace(/\s*```$/, "").trim();
      }

      const parsed = JSON.parse(cleaned);
      transMap = parsed.translations || parsed;
      successfulModel = model;
      break;
    } catch (e) {
      lastError = e;
      console.warn(`Translation attempt with ${model} failed:`, e.message);
      if (lastError.message.includes("401") || lastError.message.includes("Incorrect API key")) {
        break;
      }
    }
  }

  if (transMap && successfulModel) {
    const results = {};
    for (const [k] of entries) {
      if (typeof transMap[k] === "string" && transMap[k].trim().length > 0) {
        results[k] = {
          text: transMap[k],
          status: "AI_GENERATED",
          type: successfulModel.toUpperCase().replace(/[-.]/g, "_")
        };
      }
    }

    return jsonResponse({
      success: true,
      locale: target_locale,
      language: language_name,
      engine: successfulModel,
      translations: results
    });
  }

  return jsonResponse({
    success: false,
    error: lastError ? lastError.message : "Translation service unavailable",
    locale: target_locale
  }, 502);
}
