/* Load the research records in bounded JSON shards, then let app.js consume one array. */
(() => {
  const originalFetch = window.fetch.bind(window);
  const opportunityPath = /(?:^|\/)data\/opportunities\.json(?:[?#]|$)/;
  window.fetch = async (input, init) => {
    const requestUrl = typeof input === "string" ? input : input?.url || "";
    if (!opportunityPath.test(requestUrl)) return originalFetch(input, init);
    try {
      const names = ["opportunities-01.json", "opportunities-02.json", "opportunities-03.json", "opportunities-04.json"];
      const batches = await Promise.all(names.map(async name => {
        const response = await originalFetch("data/" + name, { cache: "no-store" });
        if (!response.ok) throw new Error("Could not load " + name + " (" + response.status + ")");
        const json = await response.json();
        if (!Array.isArray(json)) throw new Error(name + " is not a JSON array");
        return json;
      }));
      const all = batches.flat();
      const seen = new Set();
      for (const item of all) {
        if (!item.id || seen.has(item.id)) throw new Error("Duplicate or missing research record ID");
        seen.add(item.id);
      }
      return new Response(JSON.stringify(all), {
        status: 200,
        headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" }
      });
    } catch (error) {
      console.error("Ideagenie research data error:", error);
      return new Response(JSON.stringify({ error: "Research data could not be loaded. Please refresh later." }), {
        status: 503,
        headers: { "Content-Type": "application/json; charset=utf-8" }
      });
    }
  };
})();