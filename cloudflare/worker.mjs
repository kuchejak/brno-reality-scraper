const pragueClock = new Intl.DateTimeFormat("en-GB", {
  timeZone: "Europe/Prague",
  weekday: "short",
  day: "numeric",
  hour: "numeric",
  hourCycle: "h23",
});

export function workflowsFor(scheduledTime, scraperRepo, dataRepo) {
  const parts = pragueClock.formatToParts(new Date(scheduledTime));
  const local = Object.fromEntries(parts.map(({ type, value }) => [type, value]));
  const hour = Number(local.hour);
  const weeklyWindow = local.weekday === "Mon" || local.weekday === "Tue";
  const tasks = [[scraperRepo, hour >= 2 && hour < 5 ? "scrape-night.yml" : "scrape.yml", {
    as_schedule: "true",
  }]];

  if (weeklyWindow && hour === 5) tasks.push([scraperRepo, "report.yml"]);
  if (weeklyWindow && hour === 6) tasks.push([dataRepo, "backup.yml"]);
  if (Number(local.day) <= 7 && hour === 7) tasks.push([scraperRepo, "build-ruian-index.yml"]);

  return tasks;
}

export default {
  async scheduled(controller, env) {
    if (!env.GITHUB_DISPATCH_TOKEN) throw new Error("GITHUB_DISPATCH_TOKEN is missing");

    const tasks = workflowsFor(controller.scheduledTime, env.SCRAPER_REPO, env.DATA_REPO);
    const results = await Promise.allSettled(tasks.map(async ([repo, workflow, inputs]) => {
      const response = await fetch(`https://api.github.com/repos/${repo}/actions/workflows/${workflow}/dispatches`, {
        method: "POST",
        headers: {
          Accept: "application/vnd.github+json",
          Authorization: `Bearer ${env.GITHUB_DISPATCH_TOKEN}`,
          "Content-Type": "application/json",
          "User-Agent": "brno-reality-waker",
          "X-GitHub-Api-Version": "2022-11-28",
        },
        body: JSON.stringify({ ref: "main", inputs }),
      });
      if (!response.ok) throw new Error(`${repo}/${workflow}: HTTP ${response.status}`);
      console.log(`${repo}/${workflow}: dispatched`);
    }));
    const errors = results.filter(({ status }) => status === "rejected");
    if (errors.length) throw new AggregateError(errors.map(({ reason }) => reason), "GitHub dispatch failed");
  },
};
