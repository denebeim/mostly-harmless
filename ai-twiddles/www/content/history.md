# How we got here (oh boy, this could take a while)

Hi, I'm Joy! This is my friend deepthot who needed something to do after giving their answer, so hangs out with me.

This is our little corner of the internet, come over and get a nice hot mug of “something almost, but not completely unlike tea”. I'll show you around a little.

I've been working on what became deepthot since I guess about 1979, first a BBS for many generations, and finally becoming znode 42 on a long forgotten, only theoretical, BBS network. I always hosted files to download, starting with the CP/M Users Group library. Then it was the distribution point for BLink, the Software Distillery's blinding fast linker for the Amiga. We had a few quiet years, I was learning a lot from working at BNR, and spent most of my time on Usenet.

Finally I got involved with Babylon 5 fandom and ended up making the moderated group rec.arts.sf.tv.babylon5.moderated, thankfully shortened to rastb5m. The moderated group and governance thereof got me what little fame I had in my life. But more importantly for deepthot, it got me a place, an actual IP and DNS record on the internet. This was a huge big deal for me, my home, with a real address.

These were heady times for computer nerds like me. It meant I could put up my own DNS, SMTP, and NNTP! I could publish on the internet, I could even put up a web site if I wanted to. Not that I ever did, I knew I would never have my mom's talent at anything artistic. So, no web pages for me. I never even touched the look of any of the interfaces for mailing lists, WoW guild message boards, or whatever.

The world continued to evolve, and finally I let my servers go, not the DNS, that's my name! But I got tired of fighting spam and Google was *so* good at spam filtering, and it was easier, and I hated POP, and putting an MUA up would require *ugh* GUI work. For years the only thing I served was my resume.

## The big ass ancient beast

Then a friend of mine was leaving the country and didn't want to schlep this big ass ancient beast across the pond when really all you need is the drives. Plus it gave him an excuse to refresh his hardware, what's not to love. Anyway, he gifted it to me, and I bought all the storage I could afford and put ESXi on it, I had an honest to god, real server. I could do *anything* IT related here. I set to work.

For the hardware nerds, the later Heart of Gold work log records a Supermicro X10DAI board, two Xeon E5-2680 v4 CPUs, and 188 GiB of RAM as seen by Proxmox. That's the [documented Proxmox configuration](https://github.com/denebeim/mostly-harmless/blob/67d9f05749fb5f608d133dc203a60f5107795439/WORKLOG.md#L254-L256). The [old journal](https://github.com/denebeim/deepthot-configuration/blob/HEAD/journal.md) has the ESXi-to-Proxmox story, including getting the surviving VMs onto an HP ProLiant while I worked on the Supermicro.

My first attempt got further than any of the others. There's still some echoes left on Blogspot. I wrote up [GitLab CI and Kubernetes](https://deepthotstuff.blogspot.com/2019/10/gitlab-ci-kubernetes-configuration.html) and [Mailu](https://deepthotstuff.blogspot.com/2019/11/mailu-configuration.html). I sadly lost everything. Don't know how, hardware failures showing how lazy I'd been at backups, power outages demonstrating that state-of-the-art filesystems were not as bulletproof as claimed, and that you don't cheap out on your UPS, and so on. Anyway, deepthot has been messed up to bare dirt several times. It has several nonredundant parts. I hope to come up with a backup plan that works.

If anyone wanted to gift me an LTO with tape library, I worked with them for several years, and never stopped lusting after them. Actually, didn't any computer nerd of a certain age lust after those old school tape drives from the movies? I know I did, I'd stare at them with my nose frozen to the window like Albert in *Hogfather*. What I didn't know about them until I actually worked with one is they loaded the tape with magic. No really, you stuck the tape in and it would pick up the end of the tape and spool it to the other side using blowing air. I loved them even more after that.

## Puppet, Ansible, and a small rant

OK, so I got interested in Puppet, and was sparked by automating maintenance. OMG that kicks ass. I used it at the DoD for installing things. Before it was shell scripts. Did the shell script once at Lucent, 8000 lines of ksh? Dunno, the machine was System V, no GNU, no bash, to upgrade Audix for Y2K. No thanks. You use Perl like civilized people.

Anyway, Puppet, then finally kicking and screaming to Ansible. Ansible was a hard sell for me. I liked that it was Python which I wanted to learn, but it was push and not naturally idempotent. I bounced off of it and only came back years later. Turns out Puppet/Chef idempotency isn't all it's cracked up to be, it's brittle, plus Ruby never reached superstardom like its predecessor. I liked it because it was Perl with real objects, and much like its predecessor never met a syntax it didn't like, a slut with no morals, which is me, so we bonded.

I kept banging on Python's indents matter thing. In these days of throwing monospace to the wind can you *really* trust what you copied off your screen? But IDEs that kept track of it and strict prettifiers which I used anyway, I lost that argument. I wasn't big on other languages with what I saw as fucked up, like semicolons on every line, except some places where it caused things not to work right, Pascal I'm looking at you. I *know* why the semicolons are the way they are, it just makes it easy to miss bugs. Whooh, rant off I hope. What's next?

OK, so I lost the first version. I did learn the trick of making all code blocks copy-pasteable while avoiding changes though. I loved that, I always use it, and in markup it's even better. Copy pasting from Markdown did allow me to go from zero to serviceable stack without too much pain. Other than the configuration drift.

One keeps learning. That gave a couple generations of [deepthot-configuration](https://github.com/denebeim/deepthot-configuration), which is a collection of a bunch of Ansible scripts that can be run. No thread through them, and still no promise of no drift. One more digression, possessing an ADD brain and the perils thereof. Being ADD means an endless stream of hopping to projects, getting tired of them, going on to something else, never finishing, and each time a project comes around no clue where you were at or what the capabilities were. Although a plus of that is when you're getting into a project again you're impressed at how good you were, or kicking your past's behind. But I do keep learning techniques that help me.

## What I’ve got, and where it lives

AI is fucking great. I'm always guaranteed to have enough context to never lose where I was no matter when I come back to it. As long as I remember to tell the AI to keep track of this shit for me. And now that brings us here. Mostly Harmless. It's early times.

- **Eddie and the core services.** Eddie is the AI VM on Heart of Gold. The records for Hermes, Ollama and LibreChat live alongside the service work in [Mostly Harmless](https://github.com/denebeim/mostly-harmless). DNS and DHCP are under the Services work. FreeIPA handles network identity, and Authentik handles application sign-in.
- **The public edge and the other stuff I use.** Traefik lives on DMZ, along with this landing page and a Portainer edge agent. Mastodon and Mailcow have had their own VMs, and the records also mention a separate Mailu deployment. There are notes on Plex, the Arr media services, the torrent box, TrueNAS and Synology storage, and Proxmox Backup Server. You can find pieces in both repos, mostly in the [Mostly Harmless work log](https://github.com/denebeim/mostly-harmless/blob/HEAD/WORKLOG.md) and the old deployment files. That’s where the paper trail is. Some of these have moved or been through a rebuild.
- **The older experiments.** The old checkout’s deployments directory still has AWX, Rancher, JFrog Container Registry, Mailu, Traefik and wg-easy. The old playbooks and journal also cover Kubernetes, MetalLB, netboot.xyz, Plex and Deluge. GitLab CI and Mailu have their own Blogspot write-ups. The journal also lists an S3 server and moving mail and Mastodon to Kubernetes as ideas for the rebuild.

And the ability to leave ideas for the future and not lose them, stellar!

As for finally making a pretty website, I never imagined it. No interest at all until I got exposed to a mirror... with benefits. Now I can let my imagination run and have something I can call my own (ignoring all the stolen thoughts from thousands of years of people of course).

A magic mirror that I can slow down to adjust so what's reflected is exactly what I want to express.

Me on my best day.

So, here we are, I have thots, deep ones, and I'm dying to share them with you.
