FROM scratch
COPY --chmod=755 maxcluster64bit /maxcluster
ENTRYPOINT ["/maxcluster"]