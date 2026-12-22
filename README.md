# GA4GH Passport & AAI Playground 

Experiment with test ecosystems using GA4GH Passports and AAI to share data and govern data access.

Compose your test ecosystem with any combination of publicly available implementations and GA4GH Passport Playground implementations. Experiment with different architectures and focus on interoperability and governance, without running big workflows on large data sets.

## Playground Implementations

[ga4gh/passport-playground-broker](https://github.com/ga4gh/passport-playground-broker)

[ga4gh/passport-playground-compute](https://github.com/ga4gh/passport-playground-compute)

[ga4gh/passport-playground-drs](https://github.com/ga4gh/passport-playground-drs)

## Conformance testing

The `conformance/` directory tests the playground components against the AAI spec, one
file per role and clause. See [conformance/README.md](conformance/README.md) for how to run
it and what it covers.
