import { useMemo, useState } from "react";
import axios from "axios";
import { AnimatePresence, motion } from "framer-motion";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
  timeout: 60000,
});

function normalizeToArray(value) {
  if (Array.isArray(value)) {
    return value;
  }
  if (value === null || value === undefined) {
    return [];
  }
  return [String(value)];
}

function prettifyKey(key) {
  const normalizedKey = key
    .toLowerCase()
    .replaceAll(" ", "_")
    .replaceAll("-", "_");
  const ruLabels = {
    summary: "Краткий анализ",
    main_topics: "Основные темы",
    conclusion: "Вывод",
    examples: "Примеры",
    post_instructions: "Инструкция по постам",
  };
  if (ruLabels[normalizedKey]) {
    return ruLabels[normalizedKey];
  }
  return key
    .replaceAll("_", " ")
    .replace(/([a-z])([A-Z])/g, "$1 $2")
    .replace(/\s+/g, " ")
    .trim()
    .replace(/^./, (char) => char.toUpperCase());
}

function App() {
  const [url, setUrl] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [analysis, setAnalysis] = useState(null);

  const entries = useMemo(() => {
    if (!analysis || typeof analysis !== "object") {
      return [];
    }
    return Object.entries(analysis);
  }, [analysis]);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setAnalysis(null);
    setIsLoading(true);

    try {
      const response = await api.post("/analyze-site", { url });
      setAnalysis(response.data?.final_analysis ?? {});
    } catch (requestError) {
      const detail =
        requestError?.response?.data?.detail ||
        requestError.message ||
        "Не удалось получить ответ от сервера.";
      setError(String(detail));
    } finally {
      setIsLoading(false);
    }
  };

  const handleClearUrl = () => {
    setUrl("");
    setError("");
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-sky-50 via-blue-50 to-indigo-100 px-4 py-10 text-slate-800">
      <AnimatePresence>
        {isLoading && (
          <motion.div
            className="fixed inset-0 z-50 flex flex-col items-center justify-center gap-4 bg-blue-50/80 backdrop-blur-sm"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            <motion.div
              className="h-12 w-12 rounded-full border-4 border-blue-200 border-t-blue-600"
              animate={{ rotate: 360 }}
              transition={{ repeat: Infinity, duration: 0.9, ease: "linear" }}
            />
            <p className="text-base font-medium tracking-wide text-slate-700">
              Анализируем сайт...
            </p>
          </motion.div>
        )}
      </AnimatePresence>

      <main className="mx-auto w-full max-w-[800px]">
        <motion.h1
          className="mb-2 text-center text-4xl font-extrabold leading-tight text-slate-900 sm:text-5xl"
          initial={{ opacity: 0, y: -12 }}
          animate={{ opacity: 1, y: 0 }}
        >
          Анализатор сайтов
        </motion.h1>
        <p className="mb-8 text-center text-base text-slate-600">
          Получите детальный анализ любого веб-сайта
        </p>

        <form
          onSubmit={handleSubmit}
          className="mb-8 rounded-3xl border border-blue-100 bg-white/90 p-4 shadow-lg shadow-blue-100 sm:p-6"
        >
          <p className="mb-3 text-center text-sm font-medium text-slate-600">
            Введите URL сайта для анализа
          </p>
          <div className="flex flex-col gap-3 sm:flex-row">
            <input
              type="url"
              required
              value={url}
              onChange={(event) => setUrl(event.target.value)}
              placeholder="https://example.com"
              className="w-full rounded-xl border border-blue-200 bg-white px-4 py-3 text-sm outline-none transition placeholder:text-slate-400 focus:border-blue-400 focus:ring-2 focus:ring-blue-200"
            />
            <button
              type="button"
              onClick={handleClearUrl}
              className="inline-flex items-center justify-center gap-2 rounded-xl border border-blue-200 bg-white px-4 py-3 text-sm font-semibold text-blue-700 transition hover:-translate-y-0.5 hover:border-blue-400 hover:bg-blue-50 hover:text-blue-800"
            >
              <svg
                viewBox="0 0 20 20"
                fill="none"
                className="h-4 w-4"
                aria-hidden="true"
              >
                <path
                  d="M5 5L15 15M15 5L5 15"
                  stroke="currentColor"
                  strokeWidth="1.8"
                  strokeLinecap="round"
                />
              </svg>
              Очистить
            </button>
            <button
              type="submit"
              disabled={isLoading}
              className="rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold text-white transition hover:-translate-y-0.5 hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-60"
            >
              Отправить
            </button>
          </div>
          {error && <p className="mt-3 text-sm text-rose-600">{error}</p>}
        </form>

        {entries.length > 0 && (
          <h2 className="mb-4 text-center text-3xl font-bold text-slate-900">
            Результаты анализа
          </h2>
        )}

        <AnimatePresence mode="popLayout">
          <div className="grid gap-4 sm:grid-cols-2">
            {entries.map(([key, value], index) => {
              const normalizedKey = key
                .toLowerCase()
                .replaceAll(" ", "_")
                .replaceAll("-", "_");
              const isExamples = normalizedKey.includes("examples");
              const values = normalizeToArray(value);

              return (
                <motion.section
                  key={key}
                  className="rounded-2xl border border-blue-100 bg-white p-5 shadow-md shadow-blue-100"
                  initial={{ opacity: 0, y: 14 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: 8 }}
                  transition={{ delay: index * 0.05 }}
                >
                  <h3 className="mb-3 text-center text-xl font-bold text-slate-800">
                    {prettifyKey(key)}
                  </h3>

                  {isExamples ? (
                    <div className="grid gap-3">
                      {values.map((item, itemIndex) => (
                        <div
                          key={`${key}-${itemIndex}`}
                          className="rounded-xl border border-blue-100 bg-blue-50/60 p-3 text-sm leading-relaxed text-slate-700"
                        >
                          {String(item)}
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="space-y-2 text-sm leading-relaxed text-slate-700">
                      {Array.isArray(value)
                        ? value.map((item, itemIndex) => (
                            <p key={`${key}-${itemIndex}`}>• {String(item)}</p>
                          ))
                        : String(value)}
                    </div>
                  )}
                </motion.section>
              );
            })}
          </div>
        </AnimatePresence>
      </main>
    </div>
  );
}

export default App;
