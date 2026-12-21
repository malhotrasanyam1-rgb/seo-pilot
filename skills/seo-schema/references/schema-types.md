# Schema types reference

Load this only when you need field-level detail.

## Google rich-result status (checked December 2026)
- **FAQ rich results**: no longer shown in Google Search from 7 May 2026; Search Console report and Rich Results Test
  support dropped June 2026; API support dropped August 2026. FAQPage markup is still valid schema.org and can help
  other engines and AI assistants read Q&A content.
  Source: https://www.seroundtable.com/google-drops-faq-rich-results-41298.html
- **HowTo**: removed from Google results (2023).
- **Simplified results (June 2025)**: Google phased out Book Actions, Course Info, ClaimReview, Estimated Salary,
  Learning Video, Special Announcement and Vehicle Listing markup.
  Source: https://developers.google.com/search/blog/2025/06/simplifying-search-results
- **Further simplification (November 2025)**: more features removed.
  Source: https://developers.google.com/search/blog/2025/11/update-on-our-efforts
- Sitelinks search box: removed (October 2024).

Always re-check https://developers.google.com/search/docs/appearance/structured-data/search-gallery before promising a rich result.

## Fields
| Type | Required (for eligibility) | Recommended |
|---|---|---|
| Organization | name, url | logo, sameAs, contactPoint, address, description, legalName, foundingDate |
| LocalBusiness (+ subtypes) | name, address | telephone, url, geo, openingHoursSpecification, priceRange, image, sameAs, aggregateRating, areaServed |
| WebSite | name, url | publisher, inLanguage, alternateName |
| Article / BlogPosting / NewsArticle | headline, author, datePublished | image, dateModified, publisher, mainEntityOfPage, description |
| Service | name, provider | serviceType, areaServed, description, offers, url, image |
| Product | name | image, description, sku, brand, offers (price, priceCurrency, availability), aggregateRating, review, gtin |
| BreadcrumbList | itemListElement | |
| Person | name | url, jobTitle, sameAs, worksFor, image, description, knowsAbout |
| Event | name, startDate, location | endDate, eventStatus, eventAttendanceMode, image, offers, organizer |
| JobPosting | title, description, datePosted, hiringOrganization, jobLocation | validThrough, employmentType, baseSalary |
| Recipe | name, image | author, recipeIngredient, recipeInstructions, totalTime, nutrition |
| VideoObject | name, thumbnailUrl, uploadDate | description, duration, contentUrl, embedUrl |
| Review | itemReviewed, reviewRating, author | datePublished, reviewBody |

## Rules that apply to every type
1. Mark up only content visible on the page.
2. One entity graph per page; connect entities with `@id` (e.g. `https://example.com/#organization`).
3. Self-serving reviews (a business reviewing itself) are not eligible for review stars.
4. Use absolute URLs and ISO 8601 dates.
5. Author pages should exist and describe the person's real credentials.
