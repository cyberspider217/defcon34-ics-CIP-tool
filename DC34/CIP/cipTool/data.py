from pycomm3 import CIPDriver

versionId: int = 1
versionString: str = "1.0.0"
versionName: str = "ICS Village CIP Tool (DC34)"

driver: CIPDriver | None = None
cipPath: str | None = None
debug: bool = False
lastError: str | None = None
