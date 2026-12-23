/* Load opportunity cards and full dossiers, then combine them into one record array. */
(() => {
  const originalFetch = window.fetch.bind(window);
  const opportunityPath = /(?:^|\/)data\/opportunities\.json(?:[?#]|$)/;
  window.fetch = async (input, init) => {
    const requestUrl = typeof input === "string" ? input : input?.url || "";
    if (!opportunityPath.test(requestUrl)) return originalFetch(input, init);
    try {
      const cardFiles = ["opportunities-01.json", "opportunities-02.json", "opportunities-03.json", "opportunities-04.json"];
      const detailFiles = ["opportunity-details-01.json", "opportunity-details-02.json", "opportunity-details-03.json", "opportunity-details-04.json"];
      const loadJson = async (name) => {
        const response = await originalFetch("data/" + name, { cache: "no-store" });
        if (!response.ok) throw new Error("Could not load " + name + " (" + response.status + ")");
        return response.json();
      };
      const [cards, details] = await Promise.all([
        Promise.all(cardFiles.map(loadJson)),
        Promise.all(detailFiles.map(loadJson))
      ]);
      const allCards = cards.flat();
      const allDetails = details.flat();
      const cardById = new Map();
      for (const card of allCards) {
        if (!card.id || cardById.has(card.id)) throw new Error("Duplicate or missing research record ID");
        cardById.set(card.id, card);
      }
      const detailIds = new Set();
      for (const detail of allDetails) {
        if (!detail.id || detailIds.has(detail.id)) throw new Error("Duplicate or missing dossier ID");
        detailIds.add(detail.id);
        const card = cardById.get(detail.id);
        if (!card) throw new Error("Dossier has no matching opportunity card: " + detail.id);
        Object.assign(card, detail);
      }
      if (cardById.size !== 19 || detailIds.size !== cardById.size) {
        throw new Error("Research card/dossier count mismatch");
      }
      return new Response(JSON.stringify(allCards), {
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