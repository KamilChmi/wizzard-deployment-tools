# Candidate and rollback model

I separated planning, candidate verification and file replacement so that discovery and validation do not mutate the accepted baseline.

1. **Plan.** The portable example computes a sorted file-name/digest manifest for each version, sends only new or changed payloads, and records explicitly removed names. The manifest demonstrates identity checking, not authenticity; in a real delivery system the expected manifest needs an independent trust channel.
2. **Stage.** A separate fixture accepts exactly the three synthetic artifact names, assembles a candidate in a temporary directory on the same filesystem and verifies staged bytes before renaming the directory. It does not activate the candidate. The fixture assumes a trusted root and one writer.
3. **Replace and validate.** The PowerShell fixture stages a single regular file and uses same-directory replacement with a backup. A postcondition failure triggers rollback and an additional digest check of the restored baseline. Bad candidate hashes are rejected before replacement.
4. **Report.** The portable demo emits bounded JSON with its candidate status, verified item count and changed-payload bytes. The PowerShell fixture reports distinct failure conditions. Neither sample reports production deployment success.

The Python planner is in memory; no nested filesystem paths are accepted. I did not implement crash recovery, directory-level atomicity, installer discovery, adversarial filesystem safety, binary signing, process activation, multi-writer locking, or network distribution in these fixtures. A name match is not a real package identity.
