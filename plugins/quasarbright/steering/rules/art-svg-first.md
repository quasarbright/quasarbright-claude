# Project art: hand-made SVG first, AI images only when asked

Art in Mike's projects (characters, objects, icons, illustrations, favicons) starts as hand-made SVG,
drawn in code. That's the default for every new project and every new piece of art, so the art can
change as fast as the design does.

AI image generation is a separate, later step: a final polish pass that replaces the SVG art with
generated art once the project has settled. Do it only when Mike asks for it ("do the image gen
pass", "make nice art with GPT"). Never generate on your own, even when SVG art is getting hard.
But when he has rejected two SVG rounds of the same recognizable, illustrated piece (a favicon of
a real object, a character), don't make a third SVG round: say in one line that SVG isn't getting
there and offer the image-gen pass for that piece. (A black-hole favicon failed twice as SVG and
he said "this is pathetic. Use GPT.") When he asks, use the `quasarbright:image-gen` skill (OpenRouter, `openai/gpt-image-2` at
quality `low`).

Keep the SVG versions after the pass; they're useful references for later edits and new art.
