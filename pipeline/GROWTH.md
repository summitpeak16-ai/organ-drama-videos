# Subscriber growth rules (Dec 2026)

Baseline on Dec 6, 2026: 8 Shorts, ~7,100 views, 5 subscribers (about 1 subscriber per 1,400 views).
Views come in; viewers don't subscribe. Every episode must give them a reason to come back.

1. Tease tomorrow. The last line is "Tomorrow: <next question>? Follow so you don't miss it!", with the
   TOMORROW banner in sc_tips(). Tomorrow's question is saved in episodes/NEXT.txt, and the next run MUST make it.
2. Same cast, same voices. Chris Lue (male organ) and Candy (female visitor) are the brand. Kokoro is only a fallback.
3. Comment CTA. The "COMMENT A TOPIC FOR NEXT TIME!" pill is on screen in the checklist scene, and the description asks
   for the next question. When a viewer suggests a good topic, make it and credit them on screen ("Asked by @name").
4. Hook in 1 second. The question shows big on screen for the first 2.6 s, and something moves from frame 1.
5. Weekly compilation (Sundays). pipeline/compilation.py joins the newest 8 episodes into one 16:9 long video with a
   SUBSCRIBE panel. Long videos usually win more subscribers per view than Shorts. Add each new episode to episodes/titles.json.
6. Suggested pinned comment on every Short: "Tomorrow: <next> 🔜 What should the organs explain next? 👇"
7. Channel branding: branding/youtube-banner-2560x1440.png and branding/youtube-profile-800.png (made by pipeline/channel_art.py).
