import MyButton from "../UI/button/MyButton.jsx";

const completingAppointment = ({closeFunction, error, appointmentType}) => {

    return (
        <div className="d-flex flex-column justify-content-center align-items-center">
            {error ?
                <p className="mb-3">К сожалению, вы <strong>не</strong> записаны {appointmentType}. Попробуйте еще раз</p> :
                <p className="mb-3">Вы записаны {appointmentType}!</p>
            }
            <MyButton onClick={() => closeFunction()} className="mybtn-active w-25">Закрыть</MyButton>
        </div>
    )
}
export default completingAppointment