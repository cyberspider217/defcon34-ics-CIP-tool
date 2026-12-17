# Common CIP Services Cheat Sheet

Service codes used in explicit messaging. Values are hex. Many devices implement only a subset. Vendor-specific services appear in higher ranges (for example Logix tag services).

| Code | Name | Typical use |
|------|------|-------------|
| `0x01` | Get_Attributes_All | Read all attributes of class/instance |
| `0x02` | Set_Attributes_All | Write all attributes (rare / restricted) |
| `0x03` | Get_Attribute_List | Read selected attribute IDs |
| `0x04` | Set_Attribute_List | Write selected attributes |
| `0x05` | Reset | Reset device / object (types in data) |
| `0x06` | Start | Start object behavior |
| `0x07` | Stop | Stop object behavior |
| `0x08` | Create | Create instance |
| `0x09` | Delete | Delete instance |
| `0x0A` | Multiple_Service_Packet | Bundle multiple services |
| `0x0D` | Apply_Attributes | Apply pending settings |
| `0x0E` | Get_Attribute_Single | Read one attribute |
| `0x10` | Set_Attribute_Single | Write one attribute |
| `0x11` | Find_Next_Object_Instance | Enumerate instances |
| `0x15` | Restore | Restore defaults / saved state |
| `0x16` | Save | Persist settings |
| `0x17` | NOP | No operation |
| `0x18`–`0x1B` | Member services | Get/Set/Insert/Remove member |
| `0x4C` | Read_Tag (Logix) | Vendor tag read |
| `0x4D` | Write_Tag (Logix) | Vendor tag write |

In the CIP Tool:

* `services` — print this style of list in the REPL  
* `get-attr` — service `0x0E`  
* `get-all` — service `0x01`  
* `msg` — any service code  

## Minimal request anatomy

1. **Service** — what to do  
2. **Path** — class / instance / attribute (and route segments if needed)  
3. **Request data** — extra parameters (attribute lists, write values, reset type, …)  
4. **Response** — status + data (or CIP error general/extended status)

## Example: Vendor ID

```text
Service   0x0E  Get_Attribute_Single
Class     0x01  Identity
Instance  1
Attribute 1     Vendor ID
Data      (empty)
```

CIP Tool:

```text
get-attr 0x01 1 1
```

or

```text
msg 0x0E 0x01 1 1
```

## Related

* [CIP CTF overview](CIP-CTF.md)  
* [Identity Object](IdentityObject.md)  
* [Common Objects](CommonObjects.md)
