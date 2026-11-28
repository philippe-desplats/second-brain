---
title: Person
type: schema
entity: person
version: 1
schema:
  role?(array): string, "role or function, can change over time"
  skill?(array): string, "identified skill"
  preference?(array): string, "individual communication preference, different from the company's"
  history?(array): string, "historical element about the relationship with the organization"
  manages?(array): Person, "other person supervised"
  reports_to?: Person, "other person this person is supervised by"
  contact_for?(array): ProjectBrief, "project this person is the primary contact for"
  works_at?: ClientContext, "primary client entity"
  partner_at?: PartnerContext, "primary partner entity"
settings:
  validation: strict
  frontmatter:
    title?: string, "must equal name:, Basic Memory resolves wiki-links on title alone"
    aliases?(array): string, "the note's own title, written by add_title_aliases.py so Obsidian can resolve it"
    name: string, "full name, used as the title for wikilinks"
    role?: string, "role or function"
    email?: string, "primary email address"
    phone?: string, "phone number"
    linkedin?: string, "LinkedIn URL"
    works_at?: ClientContext, "primary client entity"
    partner_at?: PartnerContext, "primary partner entity"
    notes?: string, "free-form note about the person"
    last_contact?: string, "date of the last exchange, YYYY-MM-DD, computed by update_last_contact.py or set by hand"
    last_contact_source?(enum):
    - email
    - meeting
    - manual
    cadence?: integer, "how often to get back in touch, in weeks, set by the owner"
---

# Schema, Person

Represents a physical person, contact, interlocutor, decision-maker. Lets us cleanly model the reality where the same person can be both a contact at a client and a partner elsewhere, or change employers over time.

## Typical location

- `atlas/people/{slug}.md` at the workspace root (folder to be created when the first `person` is written)
- Alternatively, in `sources/{zone}/{entity}/people/` if the person only makes sense in that entity's context

Live example in this repository, `atlas/people/jane-doe.md`.

## Why this schema

Without a `person` schema, people only exist as `[contact]` observations in the entity `AGENTS.md` files, or as orphan wikilinks `[[Sam Rivera]]`. Impossible to query "all people who work at an active client", "all emails sent to Sam", "Alex's LinkedIn".

## Wikilink naming convention

`[[First Last]]` for unambiguous people.
`[[First Last (Company)]]` if two people share the same name (two Sams, two Chris).

## Contact dates

`last_contact` is the date of the last exchange with the person. `basic-memory/scripts/update_last_contact.py` computes it from the emails and meetings filed in the workspace and records where it came from in `last_contact_source`. A date set by hand (`last_contact_source: manual`) always wins over an older computed one, since many exchanges never get filed. `cadence`, in weeks, is how often the owner wants to get back in touch. `atlas/maps/people-to-contact.base` lists the people with a cadence, oldest contact first, and `/weekly-review` and `/today` name the ones overdue.

## Expected observations

- `[role]` role or function (can change over time)
- `[skill]` identified skill
- `[preference]` individual communication preference (different from the company's)
- `[history]` historical element about the relationship with the organization

## Typed relations in the frontmatter

- `works_at`, primary employing client entity
- `partner_at`, partner entity if the person carries a partnership

## Additional relations in markdown

- `manages [[Other person]]`, supervises another person
- `reports_to [[Other person]]`, is supervised by
- `contact_for [[Project]]`, primary contact for a project

## Example

```yaml
---
name: Alex Martin
type: person
schema_version: 1
role: Founder, coach and marketing
email: alex@example.com
phone: "+1 555 000 0000"
linkedin: https://linkedin.com/in/alex-martin
partner_at: Alex Martin
---

# Alex Martin

## Observations
- [role] Founder of the Bloom brand
- [skill] Digital marketing, coaching, sales funnels
- [preference] Informal address, friendly tone, email and video channel
- [history] Partnership since 2026-03, bringing marketing leads

## Relations
- partner_at [[Alex Martin]]
```
