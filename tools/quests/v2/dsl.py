# -*- coding: utf-8 -*-
"""Quest book v2 DSL. Writers import this: from dsl import Q, chapter

Q(key, x, y, title, sub, desc, tasks, rewards=(), deps=(), **opts)
  key      unique within the chapter (ascii, snake_case)
  x, y     grid position (spine left->right on y=0, spacing 2; branches at y=+-1.5, +-3 ...)
  title    short Korean title
  sub      one-line subtitle (flavour / location hint), may be ""
  desc     list of Korean lines (2-4 sentences total for normal quests)
  tasks    list of task specs (see below)
  rewards  list of reward specs (see below)
  deps     list of keys in the same chapter, or "file:key" for another chapter
  opts     live="HEX16"   reuse an existing live quest (its tasks/rewards are kept; tasks/rewards you pass are IGNORED
                          except extra rewards in extra_rewards=[...])
           tasks_override=[...] replace the tasks of a live quest (only when its original task cannot be completed)
           optional=True  side quest that is not required for chapter completion
           any=True       complete when ANY dependency is done (dependency_requirement one_completed)
           secret=True    invisible until completed
           repeat=SECONDS repeatable quest with this cooldown (bounties)
           shape="hexagon"/"gear"/"diamond"..., size=1.5 (milestones), icon="ns:item"

Task specs:
  item:<ns:id>*N            have N of the item (not consumed)
  give:<ns:id>*N            hand in N items (consumed) - use for bounties/deliveries only
  kill:<ns:entity>*N        kill N of that mob
  killtag:<ns:tag>*N        kill N mobs from an entity tag (e.g. c:bosses, minecraft:undead)
  adv:<ns:path>             have the advancement
  stat:<ns:stat>*N          vanilla custom stat reaches N (e.g. minecraft:fish_caught, minecraft:play_time in ticks,
                            minecraft:walk_one_cm in cm, minecraft:aviate_one_cm, minecraft:animals_bred,
                            minecraft:traded_with_villager, minecraft:deaths, minecraft:eat_cake_slice)
  dim:<ns:id>               enter a dimension
  struct:<ns:id or #tag>    stand inside a structure
  biome:<ns:id>             stand in a biome
  obs:entity:<ns:id>@T      look at that mob for T ticks (20 ticks = 1 s)
  obs:block:<ns:id>@T       look at that block for T ticks
  use:entity:<ns:id>        right-click that mob
  use:block:<ns:id>         right-click that block
  check                     manual checkmark (ONLY for info pages or a labelled community project)

Reward specs:
  item:<ns:id>*N   xp:<levels>   xpp:<points>
  table:<name>     one random roll from a shared reward table (see tables in SPEC)
  choice:<name>    player picks one entry from a shared table
  skill:<combat|mining|life|exploration>*N   Pufferfish skill points
"""


def Q(key, x, y, title, sub, desc, tasks, rewards=(), deps=(), **opts):
    d = dict(key=key, x=float(x), y=float(y), title=title, sub=sub, desc=list(desc),
             tasks=list(tasks), rewards=list(rewards), deps=list(deps))
    d.update(opts)
    return d


def chapter(file, title, group, icon, subtitle, quests):
    """file: ascii file name; group: one of the GROUPS keys in SPEC; subtitle: list of 1-2 Korean lines"""
    return dict(file=file, title=title, group=group, icon=icon, subtitle=list(subtitle), quests=list(quests))
