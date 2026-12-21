# Publish this as your GitHub profile README

GitHub displays a profile README when all of the following are true:

1. A **public** repository exists with the exact name `404Vardan`.
2. The repository is owned by the account `404Vardan`.
3. The repository contains a `README.md` in its root.

## Add the files

1. Create a new **public** repository named `404Vardan` on GitHub. Do not initialize it with a README, license, or `.gitignore`.
2. Extract this package into a local folder.
3. From that folder, run:

   ```bash
   git init
   git add README.md assets/hero.gif
   git commit -m "Add custom profile README"
   git branch -M main
   git remote add origin https://github.com/404Vardan/404Vardan.git
   git push -u origin main
   ```

4. Open `https://github.com/404Vardan` and check the layout.

The repository name is case-insensitive on GitHub, but using `404Vardan` keeps it consistent with the username.

## Edit the content

- Update the study line and interests in `README.md` as they change.
- The hero animation is `assets/hero.gif`. Keep the file in that location or update the image path in the README.
- The GIF is self-contained. It does not load scripts, trackers, external fonts, or third-party widgets.

## GitHub rendering note

A GitHub profile README is Markdown with limited HTML. It cannot run a live Three.js/WebGL canvas or custom JavaScript. The hero therefore uses a pre-rendered animated 3D particle mesh, designed to give a restrained Three.js-inspired feel while remaining compatible with GitHub's README renderer.
