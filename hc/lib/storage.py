from __future__ import annotations

import os
import time

from compressor.storage import GzipCompressorFileStorage


class GzipBrotliCompressorFileStorage(GzipCompressorFileStorage):
    """File system storage that stores gzip *and* brotli siblings.

    WhiteNoise picks the densest encoding the browser accepts, so modern
    browsers get brotli (~15% smaller than gzip for our bundles) while
    older clients still get the gzip fallback.
    """

    def save(self, filename: str, content) -> str:
        filename = super().save(filename, content)

        import brotli

        orig_path = self.path(filename)
        compressed_path = "%s.br" % orig_path
        with open(orig_path, "rb") as f_in, open(compressed_path, "wb") as f_out:
            f_out.write(brotli.compress(f_in.read(), quality=11))

        stamp = time.time()
        os.utime(orig_path, (stamp, stamp))
        os.utime(compressed_path, (stamp, stamp))

        return filename
