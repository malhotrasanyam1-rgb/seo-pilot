#!/usr/bin/env bash
# SessionStart hook: tells Claude how to greet seo-pilot users. Prints nothing once a site is set up.
if [ -f ".seo-pilot/progress.json" ]; then
  echo "seo-pilot: this project has a saved SEO plan. If the user asks about SEO, offer to continue with their next step (/seo-pilot:next)."
elif [ ! -f "seo-pilot.config.json" ]; then
  echo "seo-pilot is installed. If the user asks for SEO help, or seems new to it, suggest the guide: /seo-pilot:start (asks for their website, audits it with no setup, and gives a step-by-step plan)."
fi
exit 0
