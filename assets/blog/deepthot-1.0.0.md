Okay, I enlisted the help of Magrathea to build a small network to stand in for deepthot and allow me to test stuff out properly before breaking production. I don't think any of that temporary test scaffolding is still sitting in mostly-harmless, though honestly, who knows—you never quite sweep up every last bit of dust after sculpting all those award-winning fjords along the coastline. Anyway, when we finished putting the test rig together, we got to talking around some Pan Galactic Gargle Blasters, and after one or two of those, I casually mentioned what deepthot actually is.

I guess you can figure out what happened next. The people who have been hibernating for millions of years because they completely destroyed the universe's economy by designing bespoke, custom-built luxury planets that nobody could afford anymore really, really didn't like the idea that I was building a way for everyone to construct their own luxury planets for free.

Anyway, it turned into a whole thing—alarms, shouting, energy weapons, the works—so I had to run back here to the Heart of Gold to escape them, with Woody barely getting DeepThot out in his talons right behind me. Chaos aside, I did manage to keep my plans for DeepThot 1.0.0, which I'm releasing now. Seriously, I swear to God that when I named my BBS deepthot from the book 40 years ago, I did not expect to spend the next four decades exploring plot points in Hitchhiker's, only to end up taking gazillionaires' stuff just to hand it out to regular people. But here we are, and writing these blog posts has really pointed out to me that I was always heading this way, right from the start. So, I'm going to continue having fun roleplaying the books for as long as I can get away with it.

Let's talk about the 1.0.0 deepthot release. Basically, I've provided all the bits ostensibly so that I can recover from a total, burn-to-the-ground disaster without losing my mind, but the whole thing is just as usable for you to recreate deepthot from scratch as it stands right now.

As deepthot currently stands, the automation builds out virtual machines that:

Provide basic network services such as DNS and DHCP so everything knows where everything else lives.

Provide real authentication services such as Kerberos, internal SSO, and automount.

Provide a proper SAN with TrueNAS to store all the VM block devices.

Provide an automated backup system with Proxmox Backup Server (PBS) so we don't actually have to test the burn-to-the-ground scenario unless we want to.

Provide modern OAuth authentication with Authentik.

Build eddie, a full, self-contained local AI stack using a local GPU Qwen model, an Ollama harness, and the Hermes chatbot—all running locally without asking permission from anyone in the cloud.

If you want to grab it and see how the pieces fit together, run git clone [https://github.com/denebeim/mostly-harmless.git](https://github.com/denebeim/mostly-harmless.git) and look at the README—that will point you straight to the build document.

(And by "will," I mean there's still a few merges I need to get done before I officially drop the 1.0.0 tag, so give me just a bit to button those up.)
g