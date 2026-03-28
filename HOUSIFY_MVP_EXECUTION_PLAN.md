# Housify MVP Execution Plan

## Purpose
Move Housify from a demo-safe property app into an investor-testable Nairobi rental marketplace MVP focused on trust, workflow, and transaction readiness.

## Product Thesis
Most housing apps stop at listings.
Housify should win by making the rental journey feel safer and more complete:
- trusted listings
- clear landlord/agent identity
- inquiry-to-viewing workflow
- booking/payment readiness via M-Pesa

The wedge is not "more listings."
The wedge is **less chaos and less fraud** in Nairobi house hunting.

## Primary Users
### 1. House seeker
Needs:
- fast search
- confidence that a property is real
- easy way to contact or request viewing
- clarity on rent, deposit, location, and amenities

### 2. Landlord / agent
Needs:
- easy listing creation
- photo upload
- inquiry management
- trust badge / verification advantage
- lead quality and faster conversion

### 3. Admin / operator
Needs:
- moderate listings
- review reports
- verify landlord/agent identities
- feature high-quality listings

## MVP Goal
A believable end-to-end rental workflow where a user can:
1. discover a property
2. trust that it is legitimate
3. message/request viewing
4. get a response in a real thread
5. see the path toward booking/payment

## Must-Have MVP Scope

### A. Auth and roles
- seeker account
- landlord/agent account
- role-based routing after login
- profile basics: name, phone, role, avatar optional

### B. Listings
- create listing
- edit listing
- publish/unpublish
- upload multiple photos
- title, description, price, deposit, location, property type
- beds, baths, furnished/unfurnished, amenities
- availability status

### C. Discovery
- home feed
- featured/recent listings
- search by neighborhood/location
- filter by price, type, beds, furnished, short-stay vs long-term
- saved listings

### D. Listing detail
- photo gallery
- landlord/agent card
- verified badge state
- key facts: rent, deposit, type, amenities, area
- CTA: message / request viewing / call or WhatsApp

### E. Messaging + inquiry workflow
- create inquiry thread from listing detail
- continue same conversation thread across screens
- inquiry statuses: pending, responded, viewing scheduled, closed
- timestamped message history
- landlord-side inbox

### F. Trust layer
- verified landlord/agent flag
- report listing action
- listing status moderation
- duplicate/fake listing review flow (admin-side)

### G. Payment readiness
For MVP, do not overbuild a full fintech stack immediately.
Instead implement:
- booking intent / reservation state in product model
- payment method placeholder with M-Pesa-ready wording
- internal structure so a booking fee/deposit can be attached later

## What to Delay
Do **not** expand into these before the core loop feels real:
- mortgage flows
- advanced recommendations
- full maps/deep geospatial search
- complex landlord analytics
- relocation concierge as software feature
- AI chat assistant inside the app
- multi-city expansion
- investor deck polish before workflow proof

## Trust-First Product Principle
Every key screen should answer one of these questions:
- Is this place real?
- Is this person real?
- What happens next?
- How do I avoid wasting time or money?

If a feature does not improve trust, conversion, or workflow completion, it is secondary.

## Recommended Data Model

### profiles
- id
- full_name
- phone
- role (`seeker`, `landlord`, `agent`, `admin`)
- avatar_url
- is_verified
- created_at

### listings
- id
- owner_id
- title
- description
- property_type
- price
- deposit
- currency
- location_text
- neighborhood
- bedrooms
- bathrooms
- furnished
- stay_type
- amenities (json/text[])
- status (`draft`, `published`, `unpublished`, `flagged`)
- availability_status
- created_at
- updated_at

### listing_images
- id
- listing_id
- image_url
- sort_order
- created_at

### saved_listings
- id
- user_id
- listing_id
- created_at

### inquiry_threads
- id
- listing_id
- seeker_id
- owner_id
- status (`pending`, `responded`, `viewing_scheduled`, `closed`)
- created_at
- updated_at

### inquiry_messages
- id
- thread_id
- sender_id
- message
- created_at

### listing_reports
- id
- listing_id
- reporter_id
- reason
- notes
- status (`open`, `reviewed`, `dismissed`, `actioned`)
- created_at

### verification_requests
- id
- profile_id
- document_type
- document_url
- status (`pending`, `approved`, `rejected`)
- reviewed_by
- created_at

## Build Order

### Phase 1: Make the core loop real
1. Supabase auth + role handling
2. listing creation/edit/publish
3. image upload/storage path
4. listing detail fed by real data
5. inquiry thread creation + real messages

### Phase 2: Make it trustworthy
6. verified profile display
7. report listing flow
8. admin moderation states
9. improved empty/loading/error states

### Phase 3: Make it transaction-ready
10. request viewing scheduling state
11. reservation/booking intent model
12. M-Pesa integration prep layer
13. optional featured/paid listing path

## Immediate Engineering Checklist
- confirm role-based auth routes work end to end
- verify Add Listing writes complete structured records, not partial demo objects
- ensure listing images persist reliably in Supabase Storage or fallback URLs
- confirm property detail screen reads real listing + owner profile data
- confirm inquiry thread is reused instead of creating duplicate chats
- create status transitions for inquiry lifecycle
- add verification badge field to profile/listing UI
- add report listing action wired to database table

## Definition of Investor-Testable MVP
Housify is investor-testable when a live demo can show:
- a landlord logging in and posting a real listing
- photos persisting correctly
- a seeker browsing and filtering listings
- a seeker opening a real property detail page
- a seeker sending an inquiry/request viewing
- the landlord seeing and responding in a real inbox thread
- a visible trust mechanism (verification/reporting/moderation state)
- a credible M-Pesa/payment path in the roadmap or product shell

## Monetization Paths for Early Testing
Prioritize only one in the first test cycle:
1. verified landlord subscription
2. featured verified listings
3. pay-per-promoted listing

Best first bet: **verified landlord subscription**
because it aligns directly with the trust wedge.

## Suggested Founder Messaging
- "Housify is not just a listings app. It is a trust and transaction layer for Nairobi rentals."
- "We reduce wasted viewings, fake listings, and fragmented landlord-tenant communication."
- "The product goes from discovery to inquiry to booking readiness."

## Next Best Move After This Plan
Use this file as the brief for the next coding session and close the highest-risk product gaps in this order:
1. auth roles
2. listing persistence + images
3. inquiry thread reliability
4. trust layer badges/reporting

Once those work, create a short demo script and only then start polishing investor-facing presentation.
