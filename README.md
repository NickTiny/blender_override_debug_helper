# Blender Override Debug Helper

Sometimes operator poll messages in Blender can be frustraing to interpert. This tool attempts to make it easier to understand those logs and provide a better experience using `context.temp_override`.

Check [blender's documentation](https://docs.blender.org/api/current/bpy.types.Context.html#bpy.types.Context.temp_override:~:text=Logging%20Context%20Member%20Access) to learn about operator overrides.

Unfortunately Blender's [operator poll messages](https://docs.blender.org/api/current/info_gotchas_operators.html#why-does-an-operator-s-poll-fail) are not useful and many functions of Blender are not exposed to the Python API. Operators depend on Context, we can modify this context by using `context.temp_override`, but it isn't always clear what to override. 

[Logging for context override](https://projects.blender.org/blender/blender/pulls/144810) was added in Blender but the logs very noisy with lots of UI calls. This project attempts to improve on that issue, and provide the useful information that is missing from the poll messages.

## Usage

### Prepare your code
Modify your script to use logging as described in [blender's documentation](https://docs.blender.org/api/current/bpy.types.Context.html#bpy.types.Context.temp_override:~:text=Logging%20Context%20Member%20Access)

For this example we can debug the data_transfer operator.

```python
import bpy

source_obj = bpy.data.objects["Cube1"] 
target_obj = bpy.data.objects["Cube2"]

# missing argument selected_editable_objects=[source_obj, target_obj],
with bpy.context.temp_override(object=source_obj) as temp_override_handle:  
            temp_override_handle.logging_set(True) # Use this to enable logging!

            bpy.ops.object.data_transfer(
                data_type="SEAM",
                edge_mapping="NEAREST",
                mix_mode="REPLACE",
                use_object_transform=False,
            )
```


Ensure your script or add-on in blender has `logging_set(True)`. Then I can run the `blender_override_debug_helper.py` script.

### Run the script
You can run the script by calling the script file, followed by your blender executable.

```bash
./blender_override_debug_helper.py blender  
```

It also support additonal arguments you typically pass to blender

```bash
/blender_override_debug_helper.py blender  --python /path/to/my_script.py --background 
```



### Inspect the Report
While Blender is running your context logs will print in the console. They will be de-duplicated to reduce noise and make them easier to parse.

After Blender closes, you will be given a report of all members accessed by each line in your code.

```bash
==================== Report of Accessed Context Members ====================
File: /home/nick/Desktop/Text.py, Line: 10
  Code: bpy.ops.object.data_transfer(
  Members:
    - object=<Object("Cube") at 0x79052033a220>
    - screen=<Screen("Layout") at 0x790520128aa0>
    - area=None
    - scene=<Scene("Scene") at 0x790545b48420>
    - window=<Window at 0x79052003fd20>
    - region=None
    - selected_editable_objects=[1 item(s)]
----------------------------------------------------------------------
File: /home/nick/Desktop/Text.py, Line: 7
  Code: with bpy.context.temp_override(object=source_obj) as temp_override_handle:
  Members:
    - region=None
    - screen=<Screen("Layout") at 0x790520128aa0>
    - area=None
----------------------------------------------------------------------
=======================================================================
Note: If only UI elements (region, area, screen, window) were accessed, the operator may not depend on context and cannot be overridden.
```


We can notice that at line 10 of our script several members have been accessed. Including the `selected_editable_objects` item, which we haven't been using in our override. In this case we can deduce that we should pass `selected_editable_objects` in as an argument to our context override to successfully override the operator.


## Related Links
To learn more about this topic here are a few relevant links.
- [Blender Documentation: Gotchas](https://docs.blender.org/api/current/info_gotchas_operators.html#why-does-an-operator-s-poll-fail)
 - [DevTalk: Logging for Context.temp_override - Feedback](https://devtalk.blender.org/t/logging-for-context-temp-override-feedback/42991)
 - [Blender Git: Issue about Improving `temp_override` Feedback](https://projects.blender.org/blender/blender/issues/144746)