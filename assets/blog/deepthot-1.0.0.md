OK, I enlisted the the help of magrathea to build a small network to stand in for deepthot and allow me to test stuff. I don't think any of it is still in https://github.com/denebeim/mostly-harmless, but regardless. When we finished we got to talking around some pan galactic gargle blasters, when I mentioned what deepthot is.

I guess you can figure out what happened next, the people who've been hibernating because they destroyed the universe's economy by designing custom-built luxury planets, and nobody could afford their services anymore. They really didn't like that I was building a way that everyone could construct their own luxury planets for free.

Anyway, it was a whole thing, so I had to run back here to escape them, but I did keep my plans for Deepthot 1.0, which I'm releasing now. Seriously I swear to god that I did not expect to spend the next 40 years exploring plot points in hitchhikers ending up taking gazillionars stuff to just hand it to people. But here we are, and writing these blog posts has really pointed out I was always heading this way. So, I'm going to continue having fun roleplaying the books.

Let's talk about the 1.0 deepthot release. Basically, I've provided the bits ostensibly for me to recover from burned to the ground, but also usable for you to recreate deepthot as it stands now.

As deepthot currently stands it builds vms that:

1. provide basic services such as dns and dhcp
2. provide authentication services such as kerberos, internal sso, and automount
3. provide a SAN with truenas to store the VM block devices
4. provide a backup system with pbs
5. provide OAuth authentication with authentik
6. build eddie, a full ai stack using local gpu qwen model, ollama harnass, and hermes chat bot.
OK, git clone https://github.com/denebeim/mostly-harmless.git and look at README, that will point you to the build document.

(by will, I mean there's still some merges I need to get done before the 1.0.0 tag)