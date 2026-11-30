from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Destino, Perfil, Reserva, Viaje


class EstiloMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            if isinstance(campo.widget, forms.Select):
                clase = "form-select"
            elif isinstance(campo.widget, forms.CheckboxInput):
                clase = "form-check-input"
            else:
                clase = "form-control"
            campo.widget.attrs["class"] = clase


class LoginForm(EstiloMixin, AuthenticationForm):
    pass


class DestinoForm(EstiloMixin, forms.ModelForm):
    class Meta:
        model = Destino
        fields = ["nombre", "pais", "descripcion", "activo"]
        widgets = {"descripcion": forms.Textarea(attrs={"rows": 3})}


class ViajeForm(EstiloMixin, forms.ModelForm):
    class Meta:
        model = Viaje
        fields = ["destino", "titulo", "fecha_salida", "fecha_regreso", "precio", "cupos_totales"]
        widgets = {
            "fecha_salida": forms.DateInput(attrs={"type": "date"}),
            "fecha_regreso": forms.DateInput(attrs={"type": "date"}),
        }


class ReservaForm(EstiloMixin, forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ["viaje", "cantidad_pasajeros"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo se pueden reservar viajes que aún no parten.
        self.fields["viaje"].queryset = (
            Viaje.objects.filter(fecha_salida__gte=timezone.localdate()).select_related("destino")
        )


class RegistroForm(EstiloMixin, UserCreationForm):
    email = forms.EmailField(label="Correo electrónico")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.email = self.cleaned_data["email"]
        if commit:
            usuario.save()
            Perfil.objects.create(usuario=usuario, rol=Perfil.CLIENTE)
        return usuario


class PerfilUsuarioForm(EstiloMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        labels = {"first_name": "Nombre", "last_name": "Apellido", "email": "Correo electrónico"}


class PerfilTelefonoForm(EstiloMixin, forms.ModelForm):
    class Meta:
        model = Perfil
        fields = ["telefono"]
        labels = {"telefono": "Teléfono"}


class ReporteForm(EstiloMixin, forms.Form):
    desde = forms.DateField(label="Salida desde", required=False,
                            widget=forms.DateInput(attrs={"type": "date"}))
    hasta = forms.DateField(label="Salida hasta", required=False,
                            widget=forms.DateInput(attrs={"type": "date"}))
    destino = forms.ModelChoiceField(label="Destino", required=False,
                                     queryset=Destino.objects.all(),
                                     empty_label="Todos los destinos")
    estado = forms.ChoiceField(label="Estado", required=False,
                               choices=[("", "Todos los estados")] + list(Reserva.ESTADOS))
