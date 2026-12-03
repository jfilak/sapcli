"""ADT Object CLI templates"""

import sap.adt.wb

import sap.errors
from sap.errors import SAPCliError
from sap.cli.core import printout
from sap.adt.objects import ADT_OBJECT_VERSION_ACTIVE


# pylint: disable=too-few-public-methods
class ObjectActivationStats:
    """Sequential mass activation statistics"""

    def __init__(self):
        self.errors = 0
        self.warnings = 0
        self.active_objects = []
        self.inactive_objects = []


class StopObjectActivation(SAPCliError):
    """Represents a stopped sequential mass activation"""

    def __init__(self, message, stats, name, obj):
        super().__init__(message)

        self.stats = stats
        self.name = name
        self.obj = obj


class ObjectActivationWorker:
    """A helper function for consistent handling of object activation.
    By default it stops on errors and continues on warnings.
    """

    def __init__(self):
        self._continue_on_errors = False
        self._warnings_as_errors = False

    @property
    def continue_on_errors(self):
        """If true, the activation will continue in despite receiving
        activation errors.
        """

        return self._continue_on_errors

    @continue_on_errors.setter
    def continue_on_errors(self, value):
        """If true, the activation will continue in despite receiving
        activation errors.
        """

        self._continue_on_errors = value

    @property
    def warnings_as_errors(self):
        """If true, the activation will treat warnings as errors.
        """

        return self._warnings_as_errors

    @warnings_as_errors.setter
    def warnings_as_errors(self, value):
        """If true, the activation will treat warnings as errors.
        """

        self._warnings_as_errors = value

    def begin(self, count):
        """Reports start of activation"""

        if count is None or count == 1:
            printout('Activating:')
        else:
            printout(f'Activating {count} objects:')

    def start_object(self, name, index, count):
        """Reports start of object activation"""

        end = '\n'
        if count is not None and count != 1:
            end = f' ({index}/{count})\n'

        printout('*', name, end=end)

    def handle_message(self, msg):
        """Reports an activation message"""

        printout(f'-- {msg.obj_descr}')
        printout(f'   {msg.typ}: {msg.short_text}')

    def handle_results(self, name, obj, results, stats):
        """Processes activation results for a single object"""

        error = False

        if obj.active == ADT_OBJECT_VERSION_ACTIVE:
            stats.active_objects.append(obj)
        else:
            stats.inactive_objects.append(obj)

        for msg in results.messages:
            if msg.is_error:
                error = True

            if msg.is_warning:
                stats.warnings += 1
                error = self.warnings_as_errors

            if error:
                stats.errors += 1

            self.handle_message(msg)

        if (error and not self.continue_on_errors):
            raise StopObjectActivation('Stopped activation because of errors', stats, name, obj)

    def activate_object(self, obj):
        """Activates the object - for children to customize"""

        return sap.adt.wb.try_activate(obj)

    def activate_sequentially(self, name_and_obj_tuples, count=None):
        """Sequentially goes from the enumerable name_and_obj_tuples and tries
        to activate each object.
        """

        stats = ObjectActivationStats()
        self.begin(count)
        for index, item in enumerate(name_and_obj_tuples, start=1):
            name, obj = item

            self.start_object(name, index, count)
            results, _ = self.activate_object(obj)
            self.handle_results(name, obj, results, stats)

        return stats


def activate(connection, inactive_objects, console):
    """Mass-activate the given inactive objects and report results.

       Raises SAPCliError when activation produces errors.
    """

    messages = sap.adt.wb.try_mass_activate(connection, inactive_objects)

    if not messages:
        return

    error = False
    # pylint (astroid 4.4) takes the class created by XmlContainer.define()
    # for a metaclass and its instances for classes, which are not iterable
    for msg in messages:  # pylint: disable=not-an-iterable
        if msg.is_error:
            error = True

        console.printout(f'* {msg.obj_descr} ::')
        console.printout(f'| {msg.typ}: {msg.short_text}')

    if error:
        raise sap.errors.SAPCliError('Aborting because of activation errors')
