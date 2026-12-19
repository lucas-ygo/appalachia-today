// Static, evergreen guides. Original text written for this site (no copied wiki prose).
// Game numbers change with patches: each guide links to the Fallout Wiki for current details.
export interface Block { h: string; p?: string; list?: string[] }
export interface Guide {
  slug: string; title: string; category: 'Getting started' | 'Builds' | 'World'; icon: string;
  blurb: string; blocks: Block[]; wiki: { label: string; url: string };
}
const W = 'https://fallout.fandom.com/wiki/';

export const guides: Guide[] = [
  {
    slug: 'new-player-guide', title: 'New player guide', category: 'Getting started', icon: 'book',
    blurb: 'Your first hours in Appalachia: what to do, what to ignore, what to save.',
    wiki: { label: 'Fallout 76 on the Wiki', url: W + 'Fallout_76' },
    blocks: [
      { h: 'First steps', list: [
        'Finish the opening quests in Vault 76; they hand out your Pip-Boy, a starter weapon and the first perk cards.',
        'Follow the main quest "Overseer\'s Mission" for early levels, but wander: exploration pays XP too.',
        'Build a C.A.M.P. early. It gives you a free fast-travel point, a stash, crafting stations and a place to log off.',
      ]},
      { h: 'Habits that pay off', list: [
        'Scrap junk at a workbench instead of dropping it; components fuel crafting and repairs.',
        'Keep a spare of every weapon type until you know what you like.',
        'Join a team: shared XP and perks like Strange in Numbers make everything faster.',
        'Check the Pip-Boy challenges list; many complete naturally as you play.',
      ]},
      { h: 'Mistakes to avoid', list: [
        'Hoarding everything. Stash space is limited, so sell or scrap duplicates.',
        'Spending caps on fast travel to far-off places every time. Travel to your C.A.M.P. or a team-mate instead.',
        'Ignoring weight. Overencumbered means no fast travel.',
      ]},
    ],
  },
  {
    slug: 'special-and-perks', title: 'S.P.E.C.I.A.L. and perk cards', category: 'Getting started', icon: 'gear',
    blurb: 'What the seven stats do and how perk cards slot into them.',
    wiki: { label: 'S.P.E.C.I.A.L. on the Wiki', url: W + 'S.P.E.C.I.A.L._(Fallout_76)' },
    blocks: [
      { h: 'The seven stats', list: [
        'Strength: melee and heavy weapons, carry weight.',
        'Perception: rifles, VATS accuracy, detecting enemies.',
        'Endurance: health, resistance to hazards, energy and some melee perks.',
        'Charisma: team and trading perks.',
        'Intelligence: crafting, hacking, repair and XP perks.',
        'Agility: stealth, pistols, action points and some rifles.',
        'Luck: critical hits, scavenging and luck-based perks.',
      ]},
      { h: 'How cards work', p: 'Each perk card has a cost in S.P.E.C.I.A.L. points and sits under the stat that matches it. The points you put into a stat are your budget for cards in that column, so a high stat lets you slot more or stronger cards. Cards upgrade by merging duplicates. You can swap loadouts for free at any time in the Pip-Boy, so experiment.' },
      { h: 'Legendary perks', p: 'Once you reach the max level, you earn extra Legendary perk slots that add powerful bonuses on top of your normal loadout.' },
    ],
  },
  {
    slug: 'camp-basics', title: 'C.A.M.P. basics', category: 'Getting started', icon: 'tent',
    blurb: 'Where to place your camp and what to build first.',
    wiki: { label: 'C.A.M.P. on the Wiki', url: W + 'C.A.M.P._(Fallout_76)' },
    blocks: [
      { h: 'Picking a spot', list: [
        'Near a workbench, water and resources saves trips.',
        'Choose a flat area; sloped ground limits what you can place.',
        'You can move it for a small fee, so the first spot does not have to be perfect.',
      ]},
      { h: 'Build order', list: [
        'Crafting stations: workbench, armor bench, chem station, cooking station.',
        'Water purifier and generators.',
        'A few turrets for defense and a vending machine if you want to sell.',
        'Decorations last. They are the fun part but add nothing to survival.',
      ]},
    ],
  },
  {
    slug: 'heavy-gunner', title: 'Heavy gunner build', category: 'Builds', icon: 'rifle',
    blurb: 'Strength-based builds around miniguns, gatling guns and flamers.',
    wiki: { label: 'Heavy guns on the Wiki', url: W + 'Heavy_guns_(Fallout_76)' },
    blocks: [
      { h: 'Idea', p: 'Soak up damage and deliver lots of it. Pair with power armor for survivability.' },
      { h: 'Core perk cards (Strength)', list: ['Heavy Gunner: boosts heavy-weapon damage.', 'Armorer: improves armor effectiveness.'] },
      { h: 'Tips', list: ['Heavy weapons use heavy ammo, which weighs a lot. Carry a few thousand rounds at most.', 'Look for suppressive and explosive legendary effects.', 'Keep a spare repair kit.'] },
    ],
  },
  {
    slug: 'stealth-rifleman', title: 'Stealth sniper build', category: 'Builds', icon: 'eye',
    blurb: 'Perception and Agility for silent, first-shot kills.',
    wiki: { label: 'Rifles on the Wiki', url: W + 'Fallout_76_rifles' },
    blocks: [
      { h: 'Idea', p: 'Sneak up, take the first shot with a scoped rifle for a big damage multiplier, then fall back.' },
      { h: 'Core perk cards', list: ['Sniper (Perception): scoped-weapon damage and accuracy.', 'Rifleman (Perception): non-automatic rifle damage.', 'Sneak (Agility) and Covert Operative (Agility): stealth multipliers.', 'Escape Artist: retreat tools.'] },
      { h: 'Tips', list: ['Suppressors keep you hidden.', 'Wear lightweight armor to stay stealthy.', 'Long-range spots such as ridgelines give you the first strike.'] },
    ],
  },
  {
    slug: 'blocker-melee', title: 'Melee bruiser build', category: 'Builds', icon: 'sword',
    blurb: 'Strength and Endurance for close-range brawling.',
    wiki: { label: 'Melee weapons on the Wiki', url: W + 'Fallout_76_melee_weapons' },
    blocks: [
      { h: 'Idea', p: 'Close in and swing. Blocker and strong armor keep you alive; power attacks do the damage.' },
      { h: 'Core perk cards', list: ['Slugger, Martial Artist and Incisor (Strength): melee damage by weapon type.', 'Blocker (Strength): reduces incoming melee damage.', 'Fireproof, Dromedary and other Endurance cards for survivability.'] },
      { h: 'Tips', list: ['Keep a ranged backup for flying enemies.', 'Carry stimpaks and a few food buffs for longer fights.'] },
    ],
  },
  {
    slug: 'team-support', title: 'Team support build', category: 'Builds', icon: 'heart',
    blurb: 'Charisma and Intelligence for helping teams get more out of every run.',
    wiki: { label: 'Perks on the Wiki', url: W + 'Fallout_76_perks' },
    blocks: [
      { h: 'Idea', p: 'Boost the whole team with shared perks, revives and utility rather than raw damage.' },
      { h: 'Core perk cards (Charisma)', list: ['Strange in Numbers: team members share beneficial effects.', 'Lone Wanderer is the solo alternative.'] },
      { h: 'Tips', list: ['Bring chems and food for the group.', 'Revive downed allies quickly; it keeps the whole group levelling.'] },
    ],
  },
  {
    slug: 'regions', title: 'The regions of Appalachia', category: 'World', icon: 'map',
    blurb: 'A quick tour of each region, how hard it is and what it is known for.',
    wiki: { label: 'Regions on the Wiki', url: W + 'Fallout_76_locations' },
    blocks: [
      { h: 'Where to go', list: [
        'The Forest: the starting region, gentle enemies, lots of quests.',
        'Toxic Valley: polluted but rich in resources; mid-level challenge.',
        'Ash Heap: coal country with more dangerous creatures and good loot.',
        'Mire: swampy lowlands with tough creatures.',
        'Cranberry Bog: harsh, hostile terrain with high-level enemies.',
        'Savage Divide: snowy mountains in the north; hard.',
        'Skyline Valley: a later-added region for higher-level players.',
      ]},
    ],
  },
  {
    slug: 'factions', title: 'Factions guide', category: 'World', icon: 'flag',
    blurb: 'Who the major factions are and what they offer.',
    wiki: { label: 'Factions on the Wiki', url: W + 'Fallout_76_factions' },
    blocks: [
      { h: 'Major groups', list: [
        'Responders: emergency-services survivors in the Forest.',
        'Brotherhood of Steel: military order focused on tech.',
        'Enclave: remnants of the old government.',
        'Settlers and Raiders: the two societies introduced with the Wastelanders update.',
        'Free States and other groups appear in later updates.',
      ]},
      { h: 'How to deal with them', p: 'Most factions have quest chains that give rewards and daily tasks. You can usually befriend several at once; choose the ones whose rewards match your build.' },
    ],
  },
];
export const guideBySlug = (s: string) => guides.find((g) => g.slug === s)!;
